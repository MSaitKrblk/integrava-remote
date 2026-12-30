//! Integrava Remote eklemesi: bağlantı isteğinde üyelik denetimi ve istemciyle
//! hbbs arasındaki TCP bağlantısının şifrelenmesi (üyelik anahtarı açık gitmesin diye).
//!
//! Şifreleme, RustDesk istemcisindeki `key_exchange` ve `Encrypt::new_split`
//! (hbb_common/src/tcp.rs, AGPL-3.0) ile aynı baytları üretir.
use crate::common::get_arg;
use hbb_common::{
    bytes::{BufMut, Bytes, BytesMut},
    log,
    protobuf::Message as _,
    rendezvous_proto::{KeyExchange, KxParams},
};
use once_cell::sync::Lazy;
use sodiumoxide::crypto::{
    box_, generichash,
    secretbox::{self, Key, Nonce},
    sign,
};
use std::{net::SocketAddr, time::Duration};

const KX_SURUM: u32 = 1;
const KX_IMZA_ALANI: &[u8] = b"rdkx-params";
const KX_AYIRMA: &[u8] = b"rdkx-spl";
const YON_ISTEMCI: u8 = 1;
const YON_SUNUCU: u8 = 2;

// İstemci bu cümleleri olduğu gibi gösterir.
// Yeni uygulama girişi baştan ister; bu cümleyi çoğunlukla giriş penceresi olmayan eski sürüm görür.
pub const GIRIS_GEREKLI: &str =
    "Bağlanmak için üye girişi yapın. Giriş penceresi açılmıyorsa uygulamayı güncelleyin: remote.integrava.com.tr";
pub const GIRIS_GECERSIZ: &str = "Üye girişinizin süresi dolmuş. Yeniden giriş yapın.";
const ULASILAMADI: &str = "Üyelik şu anda doğrulanamıyor. Birazdan yeniden deneyin.";

/// Tek yönün anahtarı ve sayacı.
pub struct Kripto {
    anahtar: Key,
    sayac: u64,
}

impl Kripto {
    fn new(anahtar: Key) -> Self {
        Self { anahtar, sayac: 0 }
    }

    fn nonce(&mut self) -> Nonce {
        self.sayac += 1;
        let mut n = Nonce([0u8; secretbox::NONCEBYTES]);
        n.0[..std::mem::size_of::<u64>()].copy_from_slice(&self.sayac.to_le_bytes());
        n
    }

    pub fn sifrele(&mut self, veri: &[u8]) -> Bytes {
        let n = self.nonce();
        secretbox::seal(veri, &n, &self.anahtar).into()
    }

    pub fn coz(&mut self, veri: &mut BytesMut) -> bool {
        let n = self.nonce();
        match secretbox::open(veri, &n, &self.anahtar) {
            Ok(acik) => {
                veri.clear();
                veri.put_slice(&acik);
                true
            }
            Err(()) => false,
        }
    }
}

/// Bağlantı başına bir kez kullanılan sunucu anahtar çifti.
pub struct ElSikisma {
    gizli: box_::SecretKey,
    acik: [u8; box_::PUBLICKEYBYTES],
}

impl ElSikisma {
    pub fn baslat(sk: &sign::SecretKey) -> (Self, KeyExchange) {
        let (pk, gizli) = box_::gen_keypair();
        let mut acik = pk.0;
        // Bu bit, sürümün de imzalı olduğunu bildirir; X25519 biti yok sayar.
        acik[31] |= 0x80;
        let mut imzalanacak = KX_IMZA_ALANI.to_vec();
        imzalanacak.extend(
            KxParams {
                pk: acik.to_vec().into(),
                version: KX_SURUM,
                ..Default::default()
            }
            .write_to_bytes()
            .unwrap_or_default(),
        );
        let ileti = KeyExchange {
            keys: vec![sign::sign(&acik, sk).into()],
            version: KX_SURUM,
            signed_params: sign::sign(&imzalanacak, sk).into(),
            ..Default::default()
        };
        (Self { gizli, acik }, ileti)
    }

    /// İstemcinin yanıtından (gönderme, alma) anahtarlarını çıkarır.
    pub fn bitir(self, yanit: &KeyExchange) -> Option<(Kripto, Kripto)> {
        if yanit.keys.len() != 2 || yanit.version > KX_SURUM {
            return None;
        }
        let istemci = box_::PublicKey::from_slice(&yanit.keys[0])?;
        let ortak = box_::open(
            &yanit.keys[1],
            &box_::Nonce([0u8; box_::NONCEBYTES]),
            &istemci,
            &self.gizli,
        )
        .ok()?;
        let ortak = Key::from_slice(&ortak)?;
        if yanit.version == 0 {
            return Some((Kripto::new(ortak.clone()), Kripto::new(ortak)));
        }
        let turet = |yon| yon_anahtari(&ortak, yon, KX_SURUM, yanit.version, &istemci.0, &self.acik);
        Some((
            Kripto::new(turet(YON_SUNUCU)?),
            Kripto::new(turet(YON_ISTEMCI)?),
        ))
    }
}

fn yon_anahtari(
    ortak: &Key,
    yon: u8,
    sunulan: u32,
    secilen: u32,
    istemci_pk: &[u8],
    sunucu_pk: &[u8],
) -> Option<Key> {
    let mut h = generichash::State::new(Some(secretbox::KEYBYTES), Some(&ortak.0)).ok()?;
    for parca in [
        KX_AYIRMA,
        &[yon],
        &sunulan.to_le_bytes(),
        &secilen.to_le_bytes(),
        istemci_pk,
        sunucu_pk,
    ] {
        h.update(parca).ok()?;
    }
    Key::from_slice(h.finalize().ok()?.as_ref())
}

struct Ayar {
    adres: String,
    sir: String,
    istemci: reqwest::Client,
}

/// UYELIK_ZORUNLU=Y değilse None: sunucu üyeliksiz, eskisi gibi çalışır.
static AYAR: Lazy<Option<Ayar>> = Lazy::new(|| {
    if get_arg("UYELIK_ZORUNLU").to_uppercase() != "Y" {
        return None;
    }
    Some(Ayar {
        adres: get_arg("UYELIK_ADRES"),
        sir: get_arg("UYELIK_SIR"),
        istemci: reqwest::Client::builder()
            .timeout(Duration::from_secs(5))
            .redirect(reqwest::redirect::Policy::none())
            .no_proxy()
            .build()
            .unwrap_or_default(),
    })
});

pub fn ayari_denetle() -> hbb_common::ResultType<()> {
    match AYAR.as_ref() {
        None => log::info!("UYELIK_ZORUNLU=N"),
        Some(a) if a.adres.is_empty() || a.sir.len() < 32 => {
            hbb_common::bail!("UYELIK_ZORUNLU=Y iken UYELIK_ADRES ve en az 32 karakterlik UYELIK_SIR gerekir")
        }
        Some(a) => log::info!("UYELIK_ZORUNLU=Y, {}", a.adres),
    }
    Ok(())
}

#[derive(serde_derive::Deserialize)]
struct Yanit {
    izin: bool,
}

/// Bağlanmasına izin yoksa kullanıcıya gösterilecek cümleyi döndürür.
/// Üyelik servisi yanıt vermezse de izin verilmez.
pub async fn denetle(anahtar: &str, hedef: &str, adres: SocketAddr, tur: i32) -> Option<&'static str> {
    let ayar = AYAR.as_ref()?;
    if anahtar.is_empty() {
        return Some(GIRIS_GEREKLI);
    }
    let ip = hbb_common::try_into_v4(adres).ip().to_string();
    let istek = ayar
        .istemci
        .post(&ayar.adres)
        .header("X-Uyelik-Sir", &ayar.sir)
        .json(&serde_json::json!({ "anahtar": anahtar, "hedef": hedef, "ip": ip, "tur": tur }))
        .send()
        .await
        .and_then(|y| y.error_for_status());
    let yanit = match istek {
        Ok(y) => y.json::<Yanit>().await,
        Err(e) => Err(e),
    };
    match yanit {
        Ok(Yanit { izin: true }) => None,
        Ok(_) => Some(GIRIS_GECERSIZ),
        Err(e) => {
            log::error!("Üyelik servisi yanıt vermedi: {}", e);
            Some(ULASILAMADI)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn hex(b: &[u8]) -> String {
        b.iter().map(|b| format!("{:02x}", b)).collect()
    }

    // Beklenen değerler RustDesk istemcisinin test_wire_vectors testinden.
    #[test]
    fn istemciyle_ayni_baytlar() {
        let k = Key([0x11u8; 32]);
        assert_eq!(
            hex(&Kripto::new(k.clone()).sifrele(b"hello")),
            "3b768f827fdcc4af555b9e42533be6611e2c333481"
        );
        let t = |yon, sunulan| hex(&yon_anahtari(&k, yon, sunulan, 1, &[0x22; 32], &[0x33; 32]).unwrap().0);
        assert_eq!(t(YON_ISTEMCI, 1), "c189ec6e1935c0751cfc85a0f075405cae507d7925bb19687caf56cbb54e0ecf");
        assert_eq!(t(YON_SUNUCU, 1), "8a62648e9195cb10ea900c0a24d2a166c1e982347a2dc6833c3e756bf5715d36");
        assert_eq!(t(YON_ISTEMCI, 3), "25b0778ae600f9731c7fa457d1cc5d40071b0aa3d34c90b53e1d5344b0e7123a");
    }

    #[test]
    fn bozuk_yanit_reddedilir() {
        let (_, sk) = sign::gen_keypair();
        for keys in [vec![], vec![Bytes::from_static(b"x"), Bytes::from_static(b"y")]] {
            let (el, _) = ElSikisma::baslat(&sk);
            assert!(el.bitir(&KeyExchange { keys, version: 1, ..Default::default() }).is_none());
        }
    }
}
