# Integrava Remote

[RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5 tabanlı uzak masaüstü programı.
Integrava adını ve logosunu taşır, `remote.integrava.com.tr` sunucusuna hazır ayarlı gelir.

RustDesk ile bağlantılı değildir ve RustDesk tarafından desteklenmez. "RustDesk" adı ve özgün kodun telif hakkı Purslane Tech Pte. Ltd. şirketine aittir.

## İçindekiler

- `yamala.py`: RustDesk kaynağında yapılan bütün değişiklikler
- `marka/`: simge ve logolar
- `.github/workflows/derle.yml`: Windows derlemesi (Actions, "Windows derlemesi", "Run workflow")

Derleme, `IntegravaRemote.exe` ile birlikte o dosyanın üretildiği tam kaynak kodunu da verir.

## Kendiniz derlemek için

```
git clone --recurse-submodules -b 1.5.5 https://github.com/rustdesk/rustdesk
python yamala.py rustdesk
```

Sonrası için RustDesk'in kendi derleme belgelerine bakın.

## Lisans

RustDesk gibi [AGPL-3.0](LICENCE). Integrava adı ve logosu bu lisansın kapsamında değildir.

## Yayın akışı

Ana dala gönderilen değişiklik kendiliğinden yayına çıkar:

1. `derle.yml` Windows sürümünü derler (`marka/`, `yamala.py` veya kendisi değişince).
2. `test.yml` uygulamayı iki Windows makinesinde açar, kurar ve birbirine bağlar. Pencere açılmazsa, arayüzde hata kutusu varsa veya karşı ekran gelmezse durur.
3. `yayin.yml` denemeden geçen derlemeyi sıradaki numarayla (`1.5.5-3` gibi) yayınlar.
4. Aynı iş remote.integrava.com.tr'ye haber verir. Site dosyaları indirir, özetleri tutarsa yayına alır. Site kendi kendine yoklama yapmaz.

`site/` değişince yalnızca indirme sayfası yenilenir. Yayına çıkmaması gereken işler ayrı dalda yapılır.
