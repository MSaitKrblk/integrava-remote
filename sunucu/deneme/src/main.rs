//! Kullanım: deneme <hbbs-adresi> <açık-anahtar> <üye-anahtarı|-> <kip>
//! Kip: zorunlu | kapali-servis | uyeliksiz
use hbb_common::{
    base64::{engine::general_purpose::STANDARD, Engine},
    protobuf::Message as _,
    rendezvous_proto::{rendezvous_message::Union, *},
    sodiumoxide::crypto::{box_, secretbox, sign},
    tcp::{kx_version_for, FramedStream, KxTranscript, KX_PARAMS_DOMAIN},
    tokio::{self, net::UdpSocket, time::timeout},
};
use std::time::Duration;

const HEDEF: &str = "900100200";
const YOK: &str = "900100201";

async fn oku(s: &mut FramedStream) -> Option<Union> {
    let b = timeout(Duration::from_secs(8), s.next()).await.ok()??.ok()?;
    RendezvousMessage::parse_from_bytes(&b).ok()?.union
}

/// İstemcideki key_exchange (src/common.rs) ile aynı adımlar. surum: istemcinin seçeceği en yüksek sürüm.
async fn sifreli(adres: &str, anahtar: &sign::PublicKey, surum: u32) -> FramedStream {
    let mut s = FramedStream::new(adres, None, 5000).await.expect("bağlantı");
    let Some(Union::KeyExchange(ex)) = oku(&mut s).await else { panic!("sunucu anahtar değişimi göndermedi") };
    let pk = sign::verify(&ex.keys[0], anahtar).expect("imza");
    assert!(pk[31] & 0x80 != 0);
    let p = sign::verify(&ex.signed_params, anahtar).expect("ayar imzası");
    let p = KxParams::parse_from_bytes(p.strip_prefix(KX_PARAMS_DOMAIN).expect("alan")).unwrap();
    assert!(p.pk[..] == pk[..] && p.version == ex.version);
    let (acik, gizli) = box_::gen_keypair();
    let ortak = secretbox::gen_key();
    let kutu = box_::seal(&ortak.0, &box_::Nonce([0; box_::NONCEBYTES]), &box_::PublicKey::from_slice(&pk).unwrap(), &gizli);
    let picked = kx_version_for(ex.version).min(surum);
    let mut m = RendezvousMessage::new();
    m.set_key_exchange(KeyExchange { keys: vec![acik.0.to_vec().into(), kutu.into()], version: picked, ..Default::default() });
    s.send(&m).await.unwrap();
    if picked == 0 {
        s.set_key(ortak);
    } else {
        s.set_key_split(ortak, true, &KxTranscript { initiator_pk: &acik.0, responder_pk: &pk, advertised: ex.version, picked }).unwrap();
    }
    s
}

fn delik(id: &str, anahtar: &str, uye: &str) -> RendezvousMessage {
    let mut m = RendezvousMessage::new();
    m.set_punch_hole_request(PunchHoleRequest { id: id.into(), licence_key: anahtar.into(), token: uye.into(), ..Default::default() });
    m
}

fn aktarma(id: &str, uye: &str) -> RendezvousMessage {
    let mut m = RendezvousMessage::new();
    m.set_request_relay(RequestRelay { id: id.into(), uuid: "11111111-2222-4333-8444-555555555555".into(), token: uye.into(), ..Default::default() });
    m
}

async fn hedefe_gelen(u: &UdpSocket) -> Option<Union> {
    let mut b = [0u8; 65535];
    loop {
        let n = timeout(Duration::from_millis(1500), u.recv(&mut b)).await.ok()?.ok()?;
        match RendezvousMessage::parse_from_bytes(&b[..n]).ok()?.union {
            Some(Union::RegisterPeerResponse(_)) | Some(Union::RegisterPkResponse(_)) => continue,
            m => return m,
        }
    }
}

struct Sonuc(u32);
impl Sonuc {
    fn de(&mut self, ad: &str, k: bool) {
        println!("{} {ad}", if k { "GEÇTİ" } else { "KALDI" });
        self.0 += !k as u32;
    }
}

#[tokio::main]
async fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (adres, anahtar, uye, kip) = (&a[0], &a[1], if a[2] == "-" { "" } else { &a[2] }, a[3].as_str());
    let pk = sign::PublicKey::from_slice(&STANDARD.decode(anahtar).unwrap()).unwrap();
    let mut s = Sonuc(0);

    // Destek alan taraf: UDP ile kaydolur ve dinler.
    let u = UdpSocket::bind("127.0.0.1:0").await.unwrap();
    u.connect(adres.as_str()).await.unwrap();
    let mut m = RendezvousMessage::new();
    m.set_register_pk(RegisterPk { id: HEDEF.into(), uuid: vec![1; 16].into(), pk: vec![2; 32].into(), ..Default::default() });
    u.send(&m.write_to_bytes().unwrap()).await.unwrap();
    let mut m = RendezvousMessage::new();
    m.set_register_peer(RegisterPeer { id: HEDEF.into(), serial: 0, ..Default::default() });
    tokio::time::sleep(Duration::from_millis(400)).await;
    u.send(&m.write_to_bytes().unwrap()).await.unwrap();
    while hedefe_gelen(&u).await.is_some() {}

    let neden = |m: Option<Union>| match m {
        Some(Union::PunchHoleResponse(r)) => format!("{}|{:?}", r.other_failure, r.failure.enum_value_or_default()),
        Some(Union::RelayResponse(r)) => r.refuse_reason,
        x => format!("{x:?}"),
    };

    if kip == "uyeliksiz" {
        // Bugün dağıtılmış uygulama: anahtar değişimini görmezden gelir, şifresiz sorar.
        let mut c = FramedStream::new(adres.as_str(), None, 5000).await.unwrap();
        s.de("eski istemciye anahtar değişimi gelir", matches!(oku(&mut c).await, Some(Union::KeyExchange(_))));
        c.send(&delik(YOK, anahtar, "")).await.unwrap();
        s.de("eski istemci şifresiz yanıt alır", neden(oku(&mut c).await) == "|ID_NOT_EXIST");
        let mut c = FramedStream::new(adres.as_str(), None, 5000).await.unwrap();
        c.send(&delik(HEDEF, anahtar, "")).await.unwrap();
        s.de("üyeliksiz istek hedefe ulaşır", hedefe_gelen(&u).await.is_some());
        std::process::exit(s.0 as i32);
    }
    if kip == "kapali-servis" {
        let mut c = sifreli(adres, &pk, 1).await;
        c.send(&delik(HEDEF, anahtar, uye)).await.unwrap();
        s.de("servis kapalıyken izin yok", neden(oku(&mut c).await).contains("doğrulanamıyor"));
        s.de("servis kapalıyken hedef rahatsız edilmez", hedefe_gelen(&u).await.is_none());
        std::process::exit(s.0 as i32);
    }

    for (ad, t, beklenen) in [("anahtarsız", "", "üye girişi yapın"), ("uydurma anahtar", "abc", "süresi dolmuş")] {
        let mut c = sifreli(adres, &pk, 1).await;
        c.send(&delik(HEDEF, anahtar, t)).await.unwrap();
        s.de(&format!("{ad}: delik açma reddedilir"), neden(oku(&mut c).await).contains(beklenen));
        let mut c = sifreli(adres, &pk, 1).await;
        c.send(&aktarma(HEDEF, t)).await.unwrap();
        s.de(&format!("{ad}: aktarma reddedilir"), neden(oku(&mut c).await).contains(beklenen));
        let mut c = FramedStream::new(adres.as_str(), None, 5000).await.unwrap();
        c.send(&aktarma(HEDEF, t)).await.unwrap();
        s.de(&format!("{ad}: hedefe hiçbir şey gitmez"), hedefe_gelen(&u).await.is_none());
    }
    for surum in [1, 0] {
        let mut c = sifreli(adres, &pk, surum).await;
        c.send(&delik(YOK, anahtar, uye)).await.unwrap();
        s.de(&format!("üye, sürüm {surum}: olmayan ID"), neden(oku(&mut c).await) == "|ID_NOT_EXIST");
        let mut c = sifreli(adres, &pk, surum).await;
        c.send(&delik(HEDEF, anahtar, uye)).await.unwrap();
        s.de(&format!("üye, sürüm {surum}: istek hedefe ulaşır"), matches!(hedefe_gelen(&u).await, Some(Union::PunchHole(_)) | Some(Union::FetchLocalAddr(_))));
    }
    let mut c = sifreli(adres, &pk, 1).await;
    c.send(&aktarma(HEDEF, uye)).await.unwrap();
    let g = hedefe_gelen(&u).await;
    s.de("üye: aktarma hedefe ulaşır, üye anahtarı ulaşmaz", matches!(&g, Some(Union::RequestRelay(r)) if r.token.is_empty()));
    // Hedefin yanıtı şifreli kanaldan geri döner.
    if let Some(Union::RequestRelay(r)) = g {
        let mut m = RendezvousMessage::new();
        m.set_relay_response(RelayResponse { socket_addr: r.socket_addr, uuid: r.uuid, relay_server: r.relay_server, ..Default::default() });
        let mut b = FramedStream::new(adres.as_str(), None, 5000).await.unwrap();
        b.send(&m).await.unwrap();
        s.de("hedefin yanıtı üyeye döner", matches!(oku(&mut c).await, Some(Union::RelayResponse(r)) if r.refuse_reason.is_empty()));
    }
    let mut c = FramedStream::new(adres.as_str(), None, 5000).await.unwrap();
    let _ = oku(&mut c).await;
    let mut m = RendezvousMessage::new();
    m.set_key_exchange(KeyExchange { keys: vec![vec![0; 3].into()], version: 9, ..Default::default() });
    c.send(&m).await.unwrap();
    s.de("bozuk anahtar değişimi bağlantıyı kapatır", oku(&mut c).await.is_none());
    std::process::exit(s.0 as i32);
}
