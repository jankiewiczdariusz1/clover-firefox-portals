# Clover Translate · Tłumacz

**[Polski](#po-polsku)** · [Firefox translation instructions](https://support.mozilla.org/en-US/kb/website-translation)

This optional desktop style exposes Firefox's own translation control. Click the blue **Translate** button, select the source and destination, then translate. The active button turns green and Firefox shows the destination language. Reopen it to show the original. While typing a URL the button is hidden. Compact windows show the icon. Translation availability and language downloads are managed by Firefox. No Google Translate proxy or site permissions are involved.

## Install on Linux

This profile customisation is separate from the WebExtension ZIP. It uses Firefox internal selectors that may change. Tested against Firefox ESR 153 markup. Prefer Firefox's built-in menu if you do not want custom profile styles.

1. Extract the **clover-translate-toolbar-1.1.0.zip** release asset and open its `toolbar` directory. The same directory is included with the source.
2. In `about:support` find your **Profile Directory**. Keep the profile path private. Choose only your own profile. Check existing styles before enabling userChrome.css, since this setting can activate other custom styles in the same profile.
3. Run these commands from the extracted directory, replacing the example path. Review the dry run first.

```sh
PROFILE="/absolute/path/to/your/firefox/profile"
python3 -IB install.py --profile "$PROFILE" --check
python3 -IB install.py --profile "$PROFILE"
```

4. Restart Firefox at a convenient time. Visit a regular article. On an English page choose **English → Polish**, or select another available pair. Firefox may download the language files the first time.
5. To remove the managed rules, run `python3 -IB install.py --profile "$PROFILE" --remove` and restart. Review `toolkit.legacyUserProfileCustomizations.stylesheets` in `about:config`. A value already persisted by Firefox can remain enabled after removing the user.js line. Retain the setting if other styles need it.

The installer makes dated copies under `clover-translation-backups` in the chosen profile. It preserves unrelated rules and skips a pre-existing preference. A known standalone legacy Clover sheet is backed up and replaced. Restore it from the backup if needed. The helper does not edit prefs.js, start Firefox, set automatic translation or download models.

## Po polsku

Niebieski przycisk **Tłumacz** otwiera wbudowany panel Firefoksa. Wybierz na przykład **angielski → polski** lub inną dostępną parę. Podczas pracy pojawia się napis „Tłumaczenie…”. Zielony przycisk i kod języka wskazują tłumaczenie. Kliknij ponownie, żeby wrócić do oryginału. Przy małej szerokości zostaje ikona.

1. Pobierz [osobny pakiet przycisku](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/download/v1.1.0/clover-translate-toolbar-1.1.0.zip). Rozpakuj go i otwórz katalog `toolbar`. Tego archiwum nie wczytuj jako rozszerzenia.
2. Wpisz `about:support` w Firefoksie. Odszukaj katalog własnego profilu. Sprawdź jego istniejące style, bo włączenie obsługi userChrome.css może uruchomić także inne zapisane reguły.
3. W poniższych poleceniach zastąp przykładową ścieżkę prawdziwym katalogiem profilu. Pierwsze wywołanie instalatora pokazuje plan, drugie zapisuje styl z polskimi etykietami.

```sh
PROFILE="/pełna/ścieżka/do/profilu"
python3 -IB install.py --profile "$PROFILE" --check --label pl
python3 -IB install.py --profile "$PROFILE" --label pl
```

4. Uruchom ponownie przeglądarkę w dogodnym momencie. Pamiętaj, że tymczasowo wczytane rozszerzenia trzeba wtedy włączyć ponownie. Sam styl zostaje w profilu.
5. Usuwanie reguł wykonasz poleceniem `python3 -IB install.py --profile "$PROFILE" --remove`. Po restarcie sprawdź wcześniejszą wartość `toolkit.legacyUserProfileCustomizations.stylesheets`. Firefox może zachować ustawienie po usunięciu wpisu z user.js. Nie wyłączaj go, jeśli korzystają z niego inne style.

Kopie zmian trafiają do katalogu `clover-translation-backups` wewnątrz profilu. Instalator rozpoznaje jedną wcześniejszą wersję samodzielnego stylu Clover i zachowuje ją w kopii. Nie zmienia zasad automatycznego tłumaczenia ani nie pobiera modeli. Układ Firefoksa może ulec zmianie przy aktualizacji. Alternatywą jest opcja tłumaczenia w menu przeglądarki.
