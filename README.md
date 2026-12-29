# Integrava Destek

[RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5 tabanlı uzaktan destek programı.
Integrava adını ve logosunu taşır, `rustdesk.integrava.com.tr` sunucusuna hazır ayarlı gelir.

RustDesk ile bağlantılı değildir ve RustDesk tarafından desteklenmez. "RustDesk" adı ve özgün kodun telif hakkı Purslane Tech Pte. Ltd. şirketine aittir.

## İçindekiler

- `yamala.py`: RustDesk kaynağında yapılan bütün değişiklikler
- `marka/`: simge ve logolar
- `.github/workflows/derle.yml`: Windows derlemesi (Actions, "Windows derlemesi", "Run workflow")

Derleme, `IntegravaDestek.exe` ile birlikte o dosyanın üretildiği tam kaynak kodunu da verir.

## Kendiniz derlemek için

```
git clone --recurse-submodules -b 1.5.5 https://github.com/rustdesk/rustdesk
python yamala.py rustdesk
```

Sonrası için RustDesk'in kendi derleme belgelerine bakın.

## Lisans

RustDesk gibi [AGPL-3.0](LICENCE). Integrava adı ve logosu bu lisansın kapsamında değildir.
