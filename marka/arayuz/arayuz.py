"""Uygulamanın görünümünü OmniFlow'un tema sistemine uydurur. yamala.py çağırır."""
import pathlib
import re
import shutil
import sys

ANA = "flutter/lib/desktop/pages/desktop_home_page.dart"
BAG = "flutter/lib/desktop/pages/connection_page.dart"
ORTAK = "flutter/lib/common.dart"
SEKME = "flutter/lib/desktop/widgets/tabbar_widget.dart"
AYAR = "flutter/lib/desktop/pages/desktop_setting_page.dart"
CERCEVE = "flutter/lib/desktop/pages/desktop_tab_page.dart"
IMPORT = "import 'package:flutter_hbb/desktop/integrava.dart';\n"


def uygula(kok, degistir):
    def aralik(dosya, bas, son, yeni):
        """bas'tan son'a kadar (son hariç) olan parçayı değiştirir."""
        yol = kok / dosya
        t = yol.read_text(encoding="utf-8")
        if t.count(bas) != 1 or son not in t[t.index(bas):]:
            sys.exit(f"{dosya}: {bas!r} .. {son!r} bulunamadı")
        i = t.index(bas)
        yol.write_text(t[:i] + yeni + t[t.index(son, i):], encoding="utf-8")
        print("tamam:", dosya)

    shutil.copyfile(pathlib.Path(__file__).with_name("integrava.dart"), kok / "flutter/lib/desktop/integrava.dart")

    # --- Renkler ---
    for ad, eski, yeni in (("grayBg", "0xFFEFEFF2", "0xFFEDF0F3"), ("accent", "0xFF0071FF", "0xFF1463D8"),
                           ("accent50", "0x770071FF", "0x771463D8"), ("accent80", "0xAA0071FF", "0xFF1463D8"),
                           ("border", "0xFFCCCCCC", "0xFFDAE0E7"), ("button", "0xFF2C8CFF", "0xFF1463D8"),
                           ("idColor", "0xFF00B6F0", "0xFF1463D8")):
        degistir(ORTAK, f"static const Color {ad} = Color({eski});", f"static const Color {ad} = Color({yeni});")
    yol = kok / ORTAK
    t = yol.read_text(encoding="utf-8")
    a = t.index("  static ThemeData lightTheme = ThemeData(")
    k = t.index("  static ThemeData darkTheme = ThemeData(")
    s = t.index("  static ThemeMode getThemeModePreference()")
    acik, koyu = t[a:k], t[k:s]

    def d(metin, eski, yeni, adet=1):
        if metin.count(eski) != adet:
            sys.exit(f"{ORTAK} tema: {eski!r} {adet} kez bekleniyordu, {metin.count(eski)} kez bulundu")
        return metin.replace(eski, yeni)

    # Açık tema: zemin kağıt, yüzeyler beyaz.
    acik = d(acik, "scaffoldBackgroundColor: Colors.white,", "scaffoldBackgroundColor: grayBg,\n    dividerColor: border,")
    acik = d(acik, "hoverColor: Color.fromARGB(255, 224, 224, 224),", "hoverColor: Color(0xFFF5F7F9),")
    acik = d(acik, "color: Colors.black87", "color: Color(0xFF142030)", 4)
    acik = d(acik, "fillColor: grayBg,", "fillColor: Colors.white,")
    acik = d(acik, "cardColor: grayBg,", "cardColor: Colors.white,\n    cardTheme: CardTheme(\n      elevation: 0,\n"
             "      shape: RoundedRectangleBorder(\n        borderRadius: BorderRadius.circular(10),\n"
             "        side: BorderSide(color: border),\n      ),\n    ),")
    acik = d(acik, "hintColor: Color(0xFFAAAAAA)", "hintColor: Color(0xFF5D6A7A)")
    acik = d(acik, "labelColor: Colors.black87,", "labelColor: Color(0xFF5D6A7A),")
    acik = d(acik, "backgroundColor: grayBg,\n        foregroundColor: Colors.black87,",
             "backgroundColor: Colors.white,\n        foregroundColor: Color(0xFF142030),\n        minimumSize: Size(64, 36),\n"
             "        textStyle: TextStyle(\n            fontFamily: isWindows ? 'Segoe UI' : null,\n            fontSize: 14,\n            fontWeight: FontWeight.w600),\n"
             "        side: BorderSide(color: Color(0xFFB4BFCB)),")
    acik = d(acik, "primary: Colors.blue, secondary: accent, background: grayBg", "primary: accent, secondary: accent, background: Colors.white")
    acik = d(acik, "borderRadius: BorderRadius.circular(8),\n            ),",
             "borderRadius: BorderRadius.circular(6),\n            ),\n            enabledBorder: OutlineInputBorder(\n"
             "              borderRadius: BorderRadius.circular(6),\n              borderSide: BorderSide(color: Color(0xFF7E8B9A)),\n            ),\n"
             "            focusedBorder: OutlineInputBorder(\n              borderRadius: BorderRadius.circular(6),\n"
             "              borderSide: BorderSide(color: accent, width: 2),\n            ),")
    # Koyu tema: aynı mürekkep tonları.
    koyu = d(koyu, "0xFF18191E", "0xFF0E1B2C", 2)
    koyu = d(koyu, "0xFF24252B", "0xFF182B42", 5)
    koyu = d(koyu, "0xFF121212", "0xFF182B42")
    koyu = d(koyu, "hoverColor: Color.fromARGB(255, 45, 46, 53),", "hoverColor: Color(0xFF23374F),\n    dividerColor: Color(0xFF23374F),")
    koyu = d(koyu, "primary: Colors.blue,", "primary: Color(0xFF7FB0FF),")
    ortak_dugme = ("backgroundColor: MyTheme.accent,\n", "backgroundColor: MyTheme.accent,\n        elevation: 0,\n        minimumSize: Size(64, 36),\n"
                   "        textStyle: TextStyle(\n            fontFamily: isWindows ? 'Segoe UI' : null,\n            fontSize: 14,\n            fontWeight: FontWeight.w600),\n")
    acik, koyu = d(acik, *ortak_dugme), d(koyu, *ortak_dugme)
    acik, koyu = (x.replace("BorderRadius.circular(8.0)", "BorderRadius.circular(6)").replace("BorderRadius.circular(18.0)", "BorderRadius.circular(10)")
                  for x in (acik, koyu))
    yol.write_text(t[:a] + acik + koyu + t[s:], encoding="utf-8")
    print("tamam:", ORTAK, "tema")

    # OmniFlow gibi açık temayla başlar; Ayarlar'dan koyu veya sistem seçilebilir.
    degistir("libs/hbb_common/src/config.rs",
             "pub static ref DEFAULT_LOCAL_SETTINGS: RwLock<HashMap<String, String>> = Default::default();",
             "pub static ref DEFAULT_LOCAL_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([\n"
             '        ("theme".to_owned(), "light".to_owned()),\n    ]));')

    # --- Pencere: solda menü, üstte yalnızca pencere düğmeleri ---
    degistir(CERCEVE, "import 'package:flutter_hbb/desktop/pages/desktop_home_page.dart';\n", IMPORT + "import 'package:flutter_hbb/desktop/pages/desktop_home_page.dart';\n")
    aralik(CERCEVE, "            backgroundColor: Theme.of(context).colorScheme.background,", "    return isMacOS || kUseCompatibleUiMode",
           "            backgroundColor: Theme.of(context).scaffoldBackgroundColor,\n"
           "            body: Row(children: [\n"
           "              KenarCubugu(tabController: tabController),\n"
           "              Expanded(\n"
           "                child: DesktopTab(controller: tabController, showLogo: false),\n"
           "              ),\n"
           "            ])));\n")
    degistir(SEKME, "                    Expanded(\n                        child: Listener(\n                            // handle mouse wheel",
             "                    // Ana pencerede sayfalar soldaki menüden seçilir.\n"
             "                    if (tabType == DesktopTabType.main) const Spacer() else Expanded(\n"
             "                        child: Listener(\n                            // handle mouse wheel")
    degistir(SEKME, "  return tabType == DesktopTabType.main || tabType == DesktopTabType.install;", "  return tabType == DesktopTabType.install;")
    degistir("flutter/lib/main.dart", "      isMainWindow: true, alwaysOnTop: alwaysOnTop);",
             "      isMainWindow: true,\n      size: const Size(1000, 680),\n      center: true,\n      alwaysOnTop: alwaysOnTop);")

    # --- Durum satırı kenar çubuğunda ---
    degistir(BAG, "            Container(\n              width: isIncomingOnly ? 226 : null,\n              child: _buildConnStatusMsg(),\n            ),",
             "            Flexible(child: _buildConnStatusMsg()),")
    degistir(BAG, "            if (!isIncomingOnly) setupServerWidget(),\n", "")
    degistir(BAG, "    setupServerWidget() => Flexible(", "    // ignore: unused_element\n    setupServerWidget() => Flexible(")
    degistir(BAG, "  double get em => 14.0;", "  double get em => 13.0;")

    # --- Uzaktan destek sayfası ---
    degistir(BAG, "import 'package:flutter_hbb/consts.dart';\n", "import 'package:flutter_hbb/consts.dart';\n" + IMPORT)
    degistir(BAG, "  const ConnectionPage({Key? key}) : super(key: key);",
             "  /// Üstteki bildirim ve \"Bu bilgisayar\" paneli; ana sayfa verir.\n  final Widget? bildirim;\n  final Widget? buBilgisayar;\n"
             "  const ConnectionPage({Key? key, this.bildirim, this.buBilgisayar})\n      : super(key: key);")
    aralik(BAG, "    final isOutgoingOnly = bind.isOutgoingOnly();\n    return Column(\n", "  /// Callback for the connect button.", """    return LayoutBuilder(builder: (context, c) {
      final yan = c.maxWidth >= 620;
      final baglan = _buildRemoteIDTextField(context);
      final bu = widget.buBilgisayar;
      final sayfa = Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(yazi('Uzaktan destek', 'Remote support'),
              style:
                  const TextStyle(fontSize: 24, fontWeight: FontWeight.w600)),
          const SizedBox(height: 4),
          Text(
              yazi('Destek alın veya başka bir bilgisayara bağlanın.',
                  'Get help or connect to another computer.'),
              style: TextStyle(color: ikincil(context))),
          const SizedBox(height: 20),
          if (widget.bildirim != null) widget.bildirim!,
          if (bu == null)
            baglan
          else if (yan)
            IntrinsicHeight(
                child: Row(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Expanded(child: bu),
                const SizedBox(width: 20),
                Expanded(child: baglan),
              ],
            ))
          else ...[bu, const SizedBox(height: 16), baglan],
          const SizedBox(height: 20),
          Expanded(child: PeerTabPage()),
          Align(
              alignment: Alignment.centerRight, child: loadPowered(context)),
        ],
      ).paddingOnly(left: 32, right: 32, top: 14, bottom: 12);
      final enAz = yan ? 600.0 : 840.0;
      return SingleChildScrollView(
          child: SizedBox(height: max(c.maxHeight, enAz), child: sayfa));
    });
  }

""")
    degistir(BAG, "    var w = Container(\n      width: 320 + 20 * 2,\n      padding: const EdgeInsets.fromLTRB(20, 24, 20, 22),\n"
             "      decoration: BoxDecoration(\n          borderRadius: const BorderRadius.all(Radius.circular(13)),\n"
             "          border: Border.all(color: Theme.of(context).colorScheme.background)),\n      child: Ink(\n        child: Column(\n          children: [\n"
             "            getConnectionPageTitle(context, false).marginOnly(bottom: 15),\n",
             "    return Panel(\n      child: Material(\n        type: MaterialType.transparency,\n        child: Column(\n"
             "          crossAxisAlignment: CrossAxisAlignment.start,\n          children: [\n"
             "            Text(\n                yazi('Başka bir bilgisayara bağlan',\n                    'Connect to another computer'),\n                style: panelBasligi),\n"
             "            const SizedBox(height: 16),\n"
             "            Text(yazi('Karşı tarafın ID\\'si', 'Remote ID'),\n                style: TextStyle(\n                    fontSize: 13,\n"
             "                    fontWeight: FontWeight.w600,\n                    color: ikincil(context))),\n            const SizedBox(height: 6),\n")
    degistir(BAG, "    return Container(\n        constraints: const BoxConstraints(maxWidth: 600), child: w);\n", "")
    degistir(BAG, "                      },\n                    ),\n                  ),\n                ),\n              ]),\n            ),\n          ],\n        ),\n      ),\n    );\n  }\n}",
             "                      },\n                    ),\n                  ),\n                ),\n              ]),\n            ),\n"
             "            const SizedBox(height: 16),\n            Text(\n              yazi('Bağlanmak için üye girişi gerekir. Destek almak için üye olmanız gerekmez.',\n"
             "                  'Connecting requires an account. Getting help does not.'),\n"
             "              style: TextStyle(\n                  fontSize: 12, height: 1.4, color: soluk(context)),\n            ),\n"
             "          ],\n        ),\n      ),\n    );\n  }\n}")
    degistir(BAG, "                            fontFamily: 'WorkSans',\n                            fontSize: 22,\n                            height: 1.4,",
             "                            fontSize: 20,\n                            height: 1.3,")
    degistir(BAG, "                              hintText: _idInputFocused.value\n                                  ? null\n                                  : translate('Enter Remote ID'),\n"
             "                              contentPadding: const EdgeInsets.symmetric(\n                                  horizontal: 15, vertical: 13)),",
             "                              contentPadding: const EdgeInsets.symmetric(\n                                  horizontal: 12, vertical: 11)),")
    degistir(BAG, "                    return Obx(() => TextField(", "                    return TextField(")
    degistir(BAG, "                        ).workaroundFreezeLinuxMint());\n                  },\n                  onSelected:", "                        ).workaroundFreezeLinuxMint();\n                  },\n                  onSelected:")
    degistir(BAG, "              padding: const EdgeInsets.only(top: 13.0),\n              child: Row(mainAxisAlignment: MainAxisAlignment.end, children: [\n                SizedBox(\n                  height: 28.0,",
             "              padding: const EdgeInsets.only(top: 16.0),\n              child: Row(children: [\n                SizedBox(\n                  height: 36.0,")
    degistir(BAG, "                  height: 28.0,\n                  width: 28.0,\n                  decoration: BoxDecoration(\n                    border: Border.all(color: Theme.of(context).dividerColor),\n                    borderRadius: BorderRadius.circular(8),",
             "                  height: 36.0,\n                  width: 36.0,\n                  decoration: BoxDecoration(\n                    border: Border.all(color: Renk.lineStrong),\n                    borderRadius: BorderRadius.circular(6),")
    degistir(BAG, "import 'package:flutter_hbb/common/widgets/connection_page_title.dart';\n", "")

    degistir(ANA, "import 'package:flutter_hbb/consts.dart';\n", "import 'package:flutter_hbb/consts.dart';\n" + IMPORT)
    degistir(ANA, "import 'package:auto_size_text/auto_size_text.dart';\n", "")
    aralik(ANA, "    final isIncomingOnly = bind.isIncomingOnly();\n    return _buildBlock(", "  Widget _buildBlock(", """    return _buildBlock(
      child: ChangeNotifierProvider.value(
        value: gFFI.serverModel,
        child: Container(
          color: Theme.of(context).scaffoldBackgroundColor,
          child: Obx(() => ConnectionPage(
                bildirim: buildHelpCards(stateGlobal.updateUrl.value),
                buBilgisayar: _buBilgisayar(context),
              )),
        ),
      ),
    );
  }

""")
    aralik(ANA, "  Widget buildLeftPane(BuildContext context) {", "  Widget buildHelpCards(String updateUrl) {", """  void _kopyala(String metin) {
    Clipboard.setData(ClipboardData(text: metin));
    showToast(translate('Copied'));
  }

  Widget _buBilgisayar(BuildContext context) {
    etiket(String s) => Text(s,
        style: TextStyle(
            fontSize: 13,
            fontWeight: FontWeight.w600,
            color: ikincil(context)));
    return Consumer<ServerModel>(builder: (context, model, _) {
      final tekKullanimlik = model.approveMode != 'click' &&
          model.verificationMethod != kUsePermanentPassword;
      return Panel(
        child: Material(
          type: MaterialType.transparency,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(yazi('Bu bilgisayar', 'This computer'), style: panelBasligi),
              const SizedBox(height: 16),
              etiket(yazi('ID\\'niz', 'Your ID')),
              Row(children: [
                Expanded(
                  child: AnimatedBuilder(
                    animation: model.serverId,
                    builder: (_, __) => FittedBox(
                      fit: BoxFit.scaleDown,
                      alignment: Alignment.centerLeft,
                      child: SelectableText(
                        model.serverId.text,
                        maxLines: 1,
                        style: TextStyle(
                            fontSize: 32,
                            height: 1.35,
                            fontWeight: FontWeight.w300,
                            color: vurgu(context)),
                      ),
                    ),
                  ),
                ),
                IkonDugme(Icons.copy_outlined, translate('Copy'),
                    () => _kopyala(model.serverId.text.replaceAll(' ', ''))),
              ]),
              const SizedBox(height: 10),
              etiket(yazi('Tek kullanımlık şifre', 'One-time password')),
              Row(children: [
                Expanded(
                  child: AnimatedBuilder(
                    animation: model.serverPasswd,
                    builder: (_, __) => SelectableText(
                      model.serverPasswd.text,
                      maxLines: 1,
                      style: const TextStyle(fontSize: 18),
                    ),
                  ),
                ),
                if (tekKullanimlik) ...[
                  IkonDugme(Icons.copy_outlined, translate('Copy'),
                      () => _kopyala(model.serverPasswd.text)),
                  IkonDugme(Icons.refresh, translate('Refresh Password'),
                      () => bind.mainUpdateTemporaryPassword()),
                ],
                if (!bind.isDisableSettings())
                  IkonDugme(
                      Icons.edit_outlined,
                      translate('Change Password'),
                      () => DesktopSettingPage.switch2page(
                          SettingsTabKey.safety)),
              ]),
              const SizedBox(height: 14),
              const DolandiricilikUyarisi(),
            ],
          ),
        ),
      );
    });
  }

""")
    degistir(ANA, "import 'package:flutter_hbb/common/widgets/animated_rotation_widget.dart';\n", "")
    # Durum satırı kenar çubuğunda, ana sayfadan önce kurulur: aynı değişkeni önce o kaydeder.
    degistir(ANA, "  var svcStopped = false.obs;", "  final svcStopped = servisDurdu();")
    degistir(ANA, "    Get.put<RxBool>(svcStopped, tag: 'stop-service');\n", "")
    degistir(ANA, "    Get.delete<RxBool>(tag: 'stop-service');\n", "")
    degistir(CERCEVE, "    RemoteCountState.init();\n", "    servisDurdu();\n    RemoteCountState.init();\n")
    degistir(ANA, "  final _leftPaneScrollController = ScrollController();\n\n", "")
    degistir(ANA, "  final RxBool _editHover = false.obs;\n", "")
    degistir(ANA, "import 'package:flutter_hbb/desktop/pages/desktop_tab_page.dart';\n", "")
    degistir(ANA, "import '../widgets/button.dart';\n", "")
    # Pembe kart yerine beyaz panel ve ikincil düğme.
    aralik(ANA, "    return Stack(\n      children: [\n        Container(\n          margin: EdgeInsets.fromLTRB(", "  @override\n  void initState() {", """    return Panel(
      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
      child: Row(children: [
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              if (title.isNotEmpty) Text(translate(title), style: panelBasligi),
              if (content.isNotEmpty)
                Text(
                    content == 'install_tip'
                        ? yazi(
                            'Karşı tarafın yönetici izni isteyen pencereleri de görebilmesi için uygulamayı kurun.',
                            'Install the app so the helper can also see windows that ask for administrator permission.')
                        : translate(content),
                    style: TextStyle(height: 1.4, color: ikincil(context))),
            ],
          ),
        ),
        if (help != null)
          TextButton(
              onPressed: () => launchUrl(Uri.parse(link!)),
              child: Text(translate(help))),
        if (btnText.isNotEmpty)
          OutlinedButton(onPressed: onPressed, child: Text(translate(btnText)))
              .marginOnly(left: 16),
        if (closeButton == true)
          IkonDugme(Icons.close, translate('Close'), closeCard)
              .marginOnly(left: 8),
      ]),
    ).marginOnly(bottom: 16);
  }

""")

    # --- Bağlantı listesi: simge yerine adlı sekmeler, sade boş durum ---
    degistir("flutter/lib/common/widgets/peer_tab_page.dart", "                        child: Icon(model.tabIcon(t), color: color)\n                            .paddingSymmetric(horizontal: 4),",
             "                        alignment: Alignment.center,\n"
             "                        child: (isDesktop\n"
             "                                ? Text(model.tabTooltip(t),\n                                    style: TextStyle(\n                                        color: color,\n"
             "                                        fontWeight: selected\n                                            ? FontWeight.w600\n                                            : FontWeight.w400))\n"
             "                                : Icon(model.tabIcon(t), color: color))\n                            .paddingSymmetric(horizontal: 4),")
    degistir("flutter/lib/common/widgets/peer_tab_page.dart", "            bottom: BorderSide(width: 2, color: color!),", "            bottom: BorderSide(width: 2, color: MyTheme.accent),")
    degistir("flutter/lib/common/widgets/peers_view.dart",
             "                Icon(\n                  Icons.sentiment_very_dissatisfied_rounded,\n                  color: Theme.of(context).tabBarTheme.labelColor,\n                  size: 40,\n                ).paddingOnly(bottom: 10),\n", "")
    for dosya, metinler in (("src/lang/en.rs", ("No connections yet. Computers you connect to appear here.", "No favorites yet. Right-click a computer to add it.", "No other computers found on this network.")),
                            ("src/lang/tr.rs", ("Henüz bağlantı yok. Bağlandığınız bilgisayarlar burada görünür.", "Henüz favori yok. Eklemek için bir bilgisayara sağ tıklayın.", "Bu ağda başka bilgisayar bulunamadı."))):
        yol = kok / dosya
        t = yol.read_text(encoding="utf-8")
        for ad, m in zip(("empty_recent_tip", "empty_favorite_tip", "empty_lan_tip"), metinler):
            t, n = re.subn(rf'\("{ad}", "[^"]*"\)', lambda _: f'("{ad}", "{m}")', t)
            if n != 1:
                sys.exit(f"{dosya}: {ad} {n} kez bulundu")
        yol.write_text(t, encoding="utf-8")
        print("tamam:", dosya)

    KART = "flutter/lib/common/widgets/peer_card.dart"
    degistir(KART, "final peerCardUiType = PeerUiType.grid.obs;", "final peerCardUiType = PeerUiType.list.obs;")
    degistir(KART, "color: str2color('${peer.id}${peer.platform}', 0x7f),", "color: Renk.cihaz,", 2)
    degistir(KART, "import '../../common.dart';\n", "import '../../common.dart';\n" + IMPORT)
    ONERI = "flutter/lib/common/widgets/autocomplete.dart"
    degistir(ONERI, "color: str2color(\n                              '${widget.peer.id}${widget.peer.platform}', 0x7f),", "color: Renk.cihaz,")
    yol = kok / ONERI
    yol.write_text(IMPORT + yol.read_text(encoding="utf-8"), encoding="utf-8")
    # Destek alanın gördüğü bağlantı penceresi.
    CM = "flutter/lib/desktop/pages/server_page.dart"
    degistir(CM, "            Color(0xff00bfe1),\n            Color(0xff0071ff),", "            Color(0xFF0E1B2C),\n            Color(0xFF182B42),")
    degistir(CM, "color: str2color(client.name),", "color: MyTheme.accent,")

    # --- Ayarlar sayfası ---
    # Koyu temada da okunan vurgu rengi.
    degistir(AYAR, "selected ? _accentColor : null", "selected ? Theme.of(context).colorScheme.primary : null", 3)
    degistir(AYAR, "const double _kTitleFontSize = 20;", "const double _kTitleFontSize = 16;")
    degistir(AYAR, "const double _kContentFontSize = 15;", "const double _kContentFontSize = 14;")
    degistir(AYAR, "        color: _accentColor,\n        fontSize: _kTitleFontSize,\n        fontWeight: FontWeight.w400,",
             "        fontSize: 24,\n        fontWeight: FontWeight.w600,")
    degistir(AYAR, "                      style: const TextStyle(\n                        fontSize: _kTitleFontSize,\n                      ),\n                    )),\n                    ...?title_suffix",
             "                      style: const TextStyle(\n                        fontSize: _kTitleFontSize,\n                        fontWeight: FontWeight.w600,\n                      ),\n                    )),\n                    ...?title_suffix")
