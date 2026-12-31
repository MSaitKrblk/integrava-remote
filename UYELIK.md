# Üyelik

Bağlanan kişi (destek veren) üye girişi yapmadan sunucu bağlantı kurmaz. Destek alandan üyelik istenmez.

- `sunucu/`: resmi rustdesk-server'a eklenen denetim. `UYELIK_ZORUNLU=Y`, `UYELIK_ADRES`, `UYELIK_SIR` ile açılır; `Y` değilse sunucu eskisi gibi çalışır.
- `yamala.py`: `UYELIK = True` ile derlenen uygulamada giriş penceresi, üyelik sunucusunun adresi, doğrudan IP bağlantısının kapatılması.

## Yayına alma sırası

1. Üyelik servisi kurulur, e-posta denenir, yönetici üyeliği açılır.
2. Yamalı sunucu `UYELIK_ZORUNLU=N` ile eski sunucunun yerine geçer. Aynı veri klasörü (`id_ed25519`) kullanılmalı, yoksa dağıtılmış uygulamalar bağlanamaz.
3. Uygulamanın yeni sürümü yayınlanır.
4. Kullanıcılar güncelleyince `UYELIK_ZORUNLU=Y` yapılır. Eski sürümle artık kimseye bağlanılamaz, ama destek alınabilir.

Geri almak için `UYELIK_ZORUNLU=N` yeterli.

## Sınama

`sunucu/sinama.sh` yamalı hbbs'yi RustDesk istemcisinin kendi kütüphanesiyle sınar.
