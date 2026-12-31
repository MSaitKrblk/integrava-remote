#!/usr/bin/env python3
"""Sürüm klasörüne indirme sayfasını ve bütün dosyaların SHA-256 özetini yazar.

Kullanım: python site/uret.py <sürüm> <klasör>
Klasörde IntegravaRemote.exe ve bir *-kaynak.tar.gz bulunmalı.
"""
import hashlib
import pathlib
import sys

surum, klasor = sys.argv[1], pathlib.Path(sys.argv[2])
exe = klasor / "IntegravaRemote.exe"
# Sunucu hep aynı adı indirir; RustDesk sürümü addan çıkarılır.
kaynak = klasor / "IntegravaRemote-kaynak.tar.gz"
if not kaynak.exists():
    (surumlu,) = klasor.glob("*-kaynak.tar.gz")
    surumlu.rename(kaynak)


def ozet(yol):
    return hashlib.sha256(yol.read_bytes()).hexdigest()


sayfa = pathlib.Path(__file__).with_name("index.tpl.html").read_text(encoding="utf-8")
for ad, deger in (("@SURUM@", surum), ("@MB@", str(round(exe.stat().st_size / 1_000_000))), ("@SHA@", ozet(exe))):
    if ad not in sayfa:
        sys.exit(f"index.tpl.html içinde {ad} yok")
    sayfa = sayfa.replace(ad, deger)
if "</html>" not in sayfa:
    sys.exit("index.tpl.html yarım")
(klasor / "index.html").write_text(sayfa, encoding="utf-8")
(klasor / "SHA256.txt").write_text("".join(f"{ozet(y)}  {y.name}\n" for y in (exe, kaynak, klasor / "index.html")), encoding="utf-8")
