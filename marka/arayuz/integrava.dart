// OmniFlow'un tema sistemi (Maraba.Wpf/Themes/AppTheme.xaml): koyu kenar çubuğu,
// açık "kağıt" içerik alanı, beyaz paneller, tek vurgu rengi mavi.
import 'package:flutter/material.dart';
import 'package:flutter_hbb/common.dart';
import 'package:flutter_hbb/consts.dart';
import 'package:flutter_hbb/desktop/pages/connection_page.dart';
import 'package:flutter_hbb/desktop/pages/desktop_setting_page.dart';
import 'package:flutter_hbb/desktop/pages/desktop_tab_page.dart';
import 'package:flutter_hbb/desktop/widgets/tabbar_widget.dart';
import 'package:flutter_hbb/models/platform_model.dart';
import 'package:get/get.dart';
import 'package:url_launcher/url_launcher.dart';

class Renk {
  static const ink = Color(0xFF0E1B2C);
  static const inkHover = Color(0xFF182B42);
  static const inkLine = Color(0xFF23374F);
  static const inkText = Color(0xFFA9B6C6);
  // OmniFlow'da logodaki camgöbeği; burada Integrava logosundaki turkuaz.
  static const flow = Color(0xFF00D2C4);

  static const paper = Color(0xFFEDF0F3);
  static const sunken = Color(0xFFF5F7F9);
  static const line = Color(0xFFDAE0E7);
  // Bağlantı satırındaki sistem simgesinin zemini.
  static const cihaz = Color(0xFF35506E);
  static const lineStrong = Color(0xFFB4BFCB);
  static const fieldBorder = Color(0xFF7E8B9A);

  static const text = Color(0xFF142030);
  static const textSecondary = Color(0xFF465466);
  static const textMuted = Color(0xFF5D6A7A);

  static const primary = Color(0xFF1463D8);
  static const primaryHover = Color(0xFF0F53BA);
  static const warning = Color(0xFF955700);
  static const warningSoft = Color(0xFFFCF0DB);
}

// Uygulamanın kendi diline bakar: İngilizce Windows'ta Türkçe seçilmiş olabilir.
bool get turkce => translate('Settings') == 'Ayarlar';
String yazi(String tr, String en) => turkce ? tr : en;

RxBool servisDurdu() => Get.isRegistered<RxBool>(tag: 'stop-service')
    ? Get.find<RxBool>(tag: 'stop-service')
    : Get.put<RxBool>(false.obs, tag: 'stop-service');

bool _koyu(BuildContext c) => Theme.of(c).brightness == Brightness.dark;
Color ikincil(BuildContext c) => _koyu(c) ? Renk.inkText : Renk.textSecondary;
Color soluk(BuildContext c) => _koyu(c) ? Renk.inkText : Renk.textMuted;
Color vurgu(BuildContext c) =>
    _koyu(c) ? const Color(0xFF7FB0FF) : Renk.primary;

const panelBasligi = TextStyle(fontSize: 15, fontWeight: FontWeight.w600);

class Panel extends StatelessWidget {
  final Widget child;
  final EdgeInsets padding;
  const Panel(
      {Key? key, required this.child, this.padding = const EdgeInsets.all(20)})
      : super(key: key);

  @override
  Widget build(BuildContext context) => Container(
        padding: padding,
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.background,
          border: Border.all(color: Theme.of(context).dividerColor),
          borderRadius: BorderRadius.circular(10),
        ),
        child: child,
      );
}

/// Dolandırıcılık uyarısı: ID ve şifrenin hemen altında, sürekli görünür.
class DolandiricilikUyarisi extends StatelessWidget {
  const DolandiricilikUyarisi({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) => Container(
        width: double.infinity,
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
        decoration: BoxDecoration(
          color: Renk.warningSoft,
          borderRadius: BorderRadius.circular(8),
        ),
        child: Text(
          yazi(
              'Sizi arayan tanımadığınız kişilere, banka veya polis olduğunu söyleseler bile, ID ve şifrenizi vermeyin.',
              'Never give your ID and password to a caller you do not know, even if they claim to be a bank or the police.'),
          style: const TextStyle(
              fontSize: 12, height: 1.4, color: Color(0xFF6B3F00)),
        ),
      );
}

class IkonDugme extends StatelessWidget {
  final IconData ikon;
  final String ipucu;
  final VoidCallback onTap;
  const IkonDugme(this.ikon, this.ipucu, this.onTap, {Key? key})
      : super(key: key);

  @override
  Widget build(BuildContext context) => IconButton(
        icon: Icon(ikon, size: 19, color: ikincil(context)),
        tooltip: ipucu,
        onPressed: onTap,
        splashRadius: 18,
        padding: EdgeInsets.zero,
        constraints: const BoxConstraints(minWidth: 34, minHeight: 34),
      );
}

/// Ana pencerenin solunda, bütün sayfalarda duran menü.
class KenarCubugu extends StatelessWidget {
  final DesktopTabController tabController;
  const KenarCubugu({Key? key, required this.tabController}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Renk.ink,
      child: SizedBox(
        width: 232,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            GestureDetector(
              behavior: HitTestBehavior.opaque,
              onPanStart: (_) => startDragging(true),
              child: Container(
                alignment: Alignment.centerLeft,
                // macOS'ta pencere düğmeleri bu köşede durur.
                padding: EdgeInsets.fromLTRB(20, isMacOS ? 44 : 24, 20, 28),
                child: Image.asset('assets/logo_dark.png',
                    height: 36, filterQuality: FilterQuality.medium),
              ),
            ),
            Obx(() {
              final s = tabController.state.value;
              final secili = s.tabs.isEmpty ? '' : s.selectedTabInfo.key;
              final uye = gFFI.userModel.userName.value;
              return Column(children: [
                _Satir(
                    Icons.desktop_windows_outlined,
                    yazi('Uzaktan destek', 'Remote support'),
                    secili == kTabLabelHomePage,
                    () => tabController.jumpToByKey(kTabLabelHomePage)),
                Container(
                    height: 1,
                    color: Renk.inkLine,
                    margin: const EdgeInsets.symmetric(
                        horizontal: 20, vertical: 12)),
                if (!bind.isDisableSettings())
                  _Satir(Icons.settings_outlined, translate('Settings'),
                      secili == kTabLabelSettingPage,
                      () => DesktopTabPage.onAddSetting()),
                // Hesap sayfası açılır: uzaktan bağlanan kişiye karşı kilidi orada.
                if (!bind.isDisableAccount() && !bind.isDisableSettings())
                  _Satir(
                      Icons.person_outline,
                      uye.isEmpty ? yazi('Üye girişi', 'Sign in') : uye,
                      false,
                      () => DesktopSettingPage.switch2page(
                          SettingsTabKey.account)),
              ]);
            }),
            const Spacer(),
            DefaultTextStyle.merge(
              style: const TextStyle(color: Renk.inkText),
              child: const OnlineStatusWidget(),
            ).marginOnly(left: 6, right: 14),
            FutureBuilder<String>(
              future: bind.mainGetVersion(),
              builder: (_, v) => Text(
                '${yazi('Sürüm', 'Version')} ${v.data ?? ''}',
                style: const TextStyle(fontSize: 12, color: Renk.inkText),
              ),
            ).marginOnly(left: 20),
            const _Kunye().marginOnly(left: 20, right: 16, top: 6, bottom: 18),
          ],
        ),
      ),
    );
  }
}

/// Tek cümle, iki bağlantı. RustDesk'in adı kalmalı: uygulama onun üzerine kurulu.
class _Kunye extends StatelessWidget {
  const _Kunye({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    baglanti(String ad, String adres) => WidgetSpan(
          alignment: PlaceholderAlignment.baseline,
          baseline: TextBaseline.alphabetic,
          child: InkWell(
            onTap: () => launchUrl(Uri.parse(adres)),
            child: Text(ad,
                style: const TextStyle(
                    fontSize: 12,
                    height: 1.5,
                    color: Colors.white,
                    decoration: TextDecoration.underline,
                    decorationColor: Renk.inkText)),
          ),
        );
    final site = baglanti('integrava.com.tr', 'https://integrava.com.tr');
    final taban = baglanti('RustDesk', 'https://rustdesk.com');
    return Text.rich(
      TextSpan(
        children: turkce
            ? [
                site,
                const TextSpan(text: ' tarafından '),
                taban,
                const TextSpan(text: ' ile geliştirildi.'),
              ]
            : [
                const TextSpan(text: 'Made by '),
                site,
                const TextSpan(text: ', powered by '),
                taban,
                const TextSpan(text: '.'),
              ],
      ),
      style: const TextStyle(fontSize: 12, height: 1.5, color: Renk.inkText),
    );
  }
}

class _Satir extends StatelessWidget {
  final IconData ikon;
  final String ad;
  final bool secili;
  final VoidCallback onTap;
  _Satir(this.ikon, this.ad, this.secili, this.onTap);
  final _uzerinde = false.obs;

  @override
  Widget build(BuildContext context) => InkWell(
        onTap: onTap,
        onHover: (v) => _uzerinde.value = v,
        hoverColor: Renk.inkHover,
        focusColor: Renk.inkHover,
        child: Obx(() {
          final renk =
              _uzerinde.value || secili ? Colors.white : Renk.inkText;
          return Container(
            height: 42,
            color: secili ? Renk.inkHover : null,
            child: Row(children: [
              Container(width: 3, color: secili ? Renk.flow : null),
              const SizedBox(width: 17),
              Icon(ikon, size: 18, color: renk),
              const SizedBox(width: 14),
              Expanded(
                child: Text(ad,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(
                        fontSize: 14,
                        color: renk,
                        fontWeight:
                            secili ? FontWeight.w600 : FontWeight.w400)),
              ),
              const SizedBox(width: 12),
            ]),
          );
        }),
      );
}
