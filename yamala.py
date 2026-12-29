#!/usr/bin/env python3
"""RustDesk 1.5.5 kaynak kodunu Integrava Remote olarak markalar.

Kullanım: python yamala.py <rustdesk-klasörü>
Aranan metin beklenen sayıda bulunmazsa hata verir; sürüm yükseltirken
sessizce yarım kalmış bir derleme çıkmasın diye.
"""
import pathlib
import shutil
import sys

AD = "IntegravaRemote"
GORUNEN = "Integrava Remote"
FIRMA = "Integrava"
SUNUCU = "remote.integrava.com.tr"
ANAHTAR = "l5jC85ur3jLtlwXS+3WqoWxKlVTUYmbTvCrYTGmafpk="
KAYNAK = "https://remote.integrava.com.tr/kaynak"

kok = pathlib.Path(sys.argv[1]).resolve()
marka = pathlib.Path(__file__).resolve().parent / "marka"


def degistir(dosya, eski, yeni, adet=1):
    yol = kok / dosya
    metin = yol.read_bytes().decode("utf-8")
    crlf = "\r\n" in metin
    metin = metin.replace("\r\n", "\n")
    bulunan = metin.count(eski)
    if bulunan != adet:
        sys.exit(f"{dosya}: {eski!r} {adet} kez bekleniyordu, {bulunan} kez bulundu")
    metin = metin.replace(eski, yeni)
    if crlf:
        metin = metin.replace("\n", "\r\n")
    yol.write_bytes(metin.encode("utf-8"))
    print("tamam:", dosya)


# Program adı ve sunucu: her süreçte, ayar dosyası okunmadan önce geçerli olur.
CFG = "libs/hbb_common/src/config.rs"
degistir(CFG, 'APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
         f'APP_NAME: RwLock<String> = RwLock::new("{AD}".to_owned());')
degistir(CFG, "pub static ref OVERWRITE_SETTINGS: RwLock<HashMap<String, String>> = Default::default();",
         "pub static ref OVERWRITE_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([\n"
         f'        ("custom-rendezvous-server".to_owned(), "{SUNUCU}".to_owned()),\n'
         f'        ("key".to_owned(), "{ANAHTAR}".to_owned()),\n'
         "    ]));")

# Pencere başlığı ve Hakkında sayfası. RustDesk'in telif satırı yerinde kalır.
degistir("flutter/lib/desktop/widgets/tabbar_widget.dart",
         'child: const Text(\n                              "RustDesk",\n                              style: TextStyle(fontSize: 13),',
         'child: const Text(\n                              "Integrava Remote",\n                              style: TextStyle(fontSize: 13),')
HAK = "flutter/lib/desktop/pages/desktop_setting_page.dart"
degistir(HAK,
         "              InkWell(\n                  onTap: () {\n                    launchUrlString('https://rustdesk.com');\n                  },\n"
         "                  child: Text(\n                    translate('Website'),",
         "              InkWell(\n                  onTap: () {\n"
         f"                    launchUrlString('{KAYNAK}');\n"
         "                  },\n                  child: Text(\n"
         "                    'RustDesk tabanlıdır (AGPL-3.0). Kaynak kodu',")

# Dolandırıcılık uyarısı: kendi ID ve şifresinin hemen üstünde, sürekli görünür.
degistir("flutter/lib/desktop/pages/desktop_home_page.dart",
         """          if (!isOutgoingOnly)
            Text(
              translate("desk_tip"),
              overflow: TextOverflow.clip,
              style: Theme.of(context).textTheme.bodySmall,
            ),
""",
         """          if (!isOutgoingOnly)
            Text(
              translate("desk_tip"),
              overflow: TextOverflow.clip,
              style: Theme.of(context).textTheme.bodySmall,
            ),
          if (!isOutgoingOnly)
            Container(
              margin: const EdgeInsets.only(top: 10),
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: const Color(0xFFFFF1CC),
                borderRadius: BorderRadius.circular(6),
              ),
              child: Text(
                localeName.toLowerCase().startsWith('tr')
                    ? 'Sizi arayan tanımadığınız kişilere, banka veya polis olduğunu söyleseler bile, ID ve şifrenizi vermeyin.'
                    : 'Never give your ID and password to a caller you do not know, even if they claim to be a bank or the police.',
                style: const TextStyle(fontSize: 11, color: Color(0xFF5C4308)),
              ),
            ),
""")

# Windows dosya özellikleri.
RC = "flutter/windows/runner/Runner.rc"
degistir(RC, '"CompanyName", "Purslane Tech Pte. Ltd."', f'"CompanyName", "{FIRMA}"')
degistir(RC, '"FileDescription", "RustDesk Remote Desktop"', '"FileDescription", "Integrava Remote"')
degistir(RC, '"OriginalFilename", "rustdesk.exe"', f'"OriginalFilename", "{AD}.exe"')
degistir(RC, '"ProductName", "RustDesk"', '"ProductName", "Integrava Remote"')
for toml in ("Cargo.toml", "libs/portable/Cargo.toml"):
    degistir(toml, 'ProductName = "RustDesk"', 'ProductName = "Integrava Remote"')
    degistir(toml, 'FileDescription = "RustDesk Remote Desktop"', 'FileDescription = "Integrava Remote"')
    degistir(toml, 'OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{AD}.exe"')

# Simge ve logolar.
for kaynak, hedefler in {
    "icon.ico": ["res/icon.ico", "flutter/windows/runner/resources/app_icon.ico", "flutter/assets/icon.ico"],
    "tray-icon.ico": ["res/tray-icon.ico"],
    "icon.png": ["res/icon.png", "flutter/assets/icon.png"],
    "ikon.svg": ["flutter/assets/icon.svg", "res/scalable.svg"],
    "logo_light.png": ["flutter/assets/logo_light.png"],
    "logo_dark.png": ["flutter/assets/logo_dark.png"],
    "label.png": ["libs/portable/src/res/label.png"],
    "32x32.png": ["res/32x32.png"],
    "64x64.png": ["res/64x64.png"],
    "128x128.png": ["res/128x128.png"],
    "128x128@2x.png": ["res/128x128@2x.png"],
}.items():
    for h in hedefler:
        shutil.copyfile(marka / kaynak, kok / h)
print("Marka uygulandı.")
