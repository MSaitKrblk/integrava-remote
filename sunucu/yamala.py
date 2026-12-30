#!/usr/bin/env python3
"""Resmi rustdesk-server kaynağına üyelik denetimini ekler.

Kullanım: python yamala.py <rustdesk-server-klasörü>
Aranan metin beklenen sayıda bulunmazsa hata verir.
"""
import pathlib
import shutil
import sys

kok = pathlib.Path(sys.argv[1]).resolve()
burasi = pathlib.Path(__file__).resolve().parent


def degistir(dosya, eski, yeni, adet=1):
    yol = kok / dosya
    metin = yol.read_text(encoding="utf-8")
    bulunan = metin.count(eski)
    if bulunan != adet:
        sys.exit(f"{dosya}: {eski!r} {adet} kez bekleniyordu, {bulunan} kez bulundu")
    yol.write_text(metin.replace(eski, yeni), encoding="utf-8")
    print("tamam:", dosya)


shutil.copyfile(burasi / "uyelik.rs", kok / "src/uyelik.rs")
degistir("src/lib.rs", "mod version;", "mod uyelik;\nmod version;")

# Yeni istemcilerin anahtar değişimi alanları.
degistir("libs/hbb_common/protos/rendezvous.proto",
         "message KeyExchange {\n  repeated bytes keys = 1; \n}",
         "message KeyExchange {\n  repeated bytes keys = 1; \n  uint32 version = 2;\n  bytes signed_params = 3;\n}\n\n"
         "message KxParams {\n  bytes pk = 1;\n  uint32 version = 2;\n}")

RS = "src/rendezvous_server.rs"
degistir(RS, "enum Sink {\n    TcpStream(TcpStreamSink),",
         "enum Sink {\n    TcpStream(TcpStreamSink, Option<crate::uyelik::Kripto>),")
degistir(RS, """                    Sink::TcpStream(s) => {
                        allow_err!(s.send(Bytes::from(bytes)).await);
""", """                    Sink::TcpStream(s, kripto) => {
                        let bytes = match kripto {
                            Some(k) => k.sifrele(&bytes),
                            None => Bytes::from(bytes),
                        };
                        allow_err!(s.send(bytes).await);
""")
degistir(RS, "        let (key, sk) = Self::get_server_sk(key)?;\n",
         "        let (key, sk) = Self::get_server_sk(key)?;\n        crate::uyelik::ayari_denetle()?;\n")

# Bağlantı isteği iki yoldan gelir: delik açma ve aktarma. İkisi de denetlenir.
degistir(RS, """            return Ok((msg_out, None));
        }
        let id = ph.id;
        // punch hole request from A, relay to B,""", """            return Ok((msg_out, None));
        }
        if let Some(neden) =
            crate::uyelik::denetle(&ph.token, &ph.id, addr, ph.conn_type.value()).await
        {
            let mut msg_out = RendezvousMessage::new();
            msg_out.set_punch_hole_response(PunchHoleResponse {
                other_failure: neden.to_owned(),
                ..Default::default()
            });
            return Ok((msg_out, None));
        }
        let id = ph.id;
        // punch hole request from A, relay to B,""")
degistir(RS, """                        return false;
                    }
                    // there maybe several attempt, so sink can be none
                    if let Some(sink) = sink.take() {
                        self.tcp_punch.lock().await.insert(try_into_v4(addr), sink);
                    }
                    if let Some(peer) = self.pm.get_in_memory(&rf.id).await {""", """                        return false;
                    }
                    if let Some(neden) =
                        crate::uyelik::denetle(&rf.token, &rf.id, addr, rf.conn_type.value()).await
                    {
                        let mut msg_out = RendezvousMessage::new();
                        msg_out.set_relay_response(RelayResponse {
                            refuse_reason: neden.to_owned(),
                            ..Default::default()
                        });
                        Self::send_to_sink(sink, msg_out).await;
                        return false;
                    }
                    // there maybe several attempt, so sink can be none
                    if let Some(sink) = sink.take() {
                        self.tcp_punch.lock().await.insert(try_into_v4(addr), sink);
                    }
                    if let Some(peer) = self.pm.get_in_memory(&rf.id).await {""")

# İstemciyle şifreli kanal.
degistir(RS, """            sink = Some(Sink::TcpStream(a));
            while let Ok(Some(Ok(bytes))) = timeout(30_000, b.next()).await {
""", """            sink = Some(Sink::TcpStream(a, None));
            let mut el = None;
            let mut alma: Option<crate::uyelik::Kripto> = None;
            if let Some(sk) = self.inner.sk.as_ref() {
                let (e, ileti) = crate::uyelik::ElSikisma::baslat(sk);
                let mut msg_out = RendezvousMessage::new();
                msg_out.set_key_exchange(ileti);
                Self::send_to_sink(&mut sink, msg_out).await;
                el = Some(e);
            }
            while let Ok(Some(Ok(mut bytes))) = timeout(30_000, b.next()).await {
                if let Some(k) = alma.as_mut() {
                    if !k.coz(&mut bytes) {
                        log::warn!("Şifresi çözülemeyen ileti: {}", addr);
                        break;
                    }
                } else if let Some(e) = el.take() {
                    // Yanıt yalnızca ilk ileti olabilir; vermeyen istemci şifresiz sürer.
                    if let Ok(RendezvousMessage {
                        union: Some(rendezvous_message::Union::KeyExchange(ex)),
                        ..
                    }) = RendezvousMessage::parse_from_bytes(&bytes)
                    {
                        let Some((gonderme, k)) = e.bitir(&ex) else {
                            log::warn!("Geçersiz anahtar değişimi: {}", addr);
                            break;
                        };
                        if let Some(Sink::TcpStream(_, g)) = sink.as_mut() {
                            *g = Some(gonderme);
                        }
                        alma = Some(k);
                        continue;
                    }
                }
""")
print("Sunucu yamalandı.")
