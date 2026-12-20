# Clover Portals

**[English](README.md) · [Pobierz wydanie](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/latest) · [Umiejętność Codexa](skills/firefox-portals/SKILL.md)**

Chcesz odnaleźć ustawienia repozytorium lub serwera w używanym już Firefoksie? Otwórz stronę, kliknij koniczynkę i wybierz **Portale → Sprawdź kartę i wskaż ustawienia**. Jeśli dodatek znajdzie jeden pasujący element, zaznaczy go na pięć sekund. Sam decydujesz o kliknięciu.

Panel działa po polsku i angielsku. Możesz używać go bez terminala i bez Codexa. Oddzielny projekt [Clover Firefox Government Services](https://github.com/jankiewiczdariusz1/clover-firefox-government-services) nadal służy do obsługi polskich usług publicznych.

## Formularze

1. Otwórz zaufaną stronę HTTPS z listy portali. Własną domenę możesz dodać w **Opcje → Moje portale HTTPS**. Sprawdź adres w przeglądarce.
2. Wybierz **Formularze → Zaproponuj pola**. Wpisz dane w podglądzie lub wybierz **Wklej dane kontaktowe**. Przykład do wypróbowania na stronie testowej

```text
Imię: Anna
Nazwisko: Przykładowa
E-mail: anna@example.org
Miasto: Warszawa
Kod pocztowy: 00-001
```

3. Wybierz **Dopasuj do podglądu**, popraw wartości i zaznacz tylko właściwe pola. Przyciskiem **Wpisz zaznaczone** przeniesiesz je na stronę. Sprawdź wynik. Samodzielnie zdecyduj o wysyłce.
4. **Cofnij** czyści niezmienione wpisy dodatku w bieżącym dokumencie. Witryna może od razu zareagować na wpisanie lub wyczyszczenie pola. Cofnięcie nie wycofa zmian już zapisanych na serwerze.

Dopasowanie odbywa się lokalnie według polskich i angielskich etykiet, typu pola i znacznika autouzupełniania. Działa na pustych, widocznych polach kontaktowych w głównym dokumencie, w formularzach tego samego pochodzenia. Brak zaznaczeń domyślnych. Dodatek pomija m.in. zgody, pliki, pola haseł i rozpoznane formularze płatności. Reguły nie rozpoznają każdego nietypowego pola. Nigdy nie wklejaj sekretów ani numerów dokumentów. Po dwóch minutach wykonaj nowy podgląd.

## Pomoc na stronie i lokalna AI

- **Portale → Sprawdź błędy** rozpoznaje wybrane komunikaty, m.in. 403, 404, 409, 429, błędy serwera i niepoprawne pola. Wskazówki powstają lokalnie bez modelu.
- **Portale → Zapytaj lokalną AI** przyjmuje krótki cel, np. „Chcę zmienić język”. Model otrzymuje cel i kategorie jednoznacznych elementów. Wskazanie trwa osiem sekund. Przyciski obsługujesz sam.
- **Język i AI → Wczytaj artykuł** pobiera widoczne akapity z sekcji artykułu lub głównej części zapisanego portalu. **AI · PDF i głos** otwiera kartę pracy z tekstem. Możesz także przenieść tu fragment z pola tekstowego. PDF z warstwą tekstową może mieć do 8 MiB. Podgląd obejmuje do 20 stron i 8000 znaków. Skany wymagają osobnego OCR. Sprawdź zakres i usuń dane wrażliwe przed wybraniem **Uruchom lokalnie**. Porównaj odpowiedź ze źródłem.
- **Clover Voice** sprawdza dostępność dyktowania i ustawia kursor w podglądzie. W działającym Clover Voice na KDE naciśnij **Ctrl+Alt+D**, podyktuj i powtórz skrót. **Esc** anuluje. Nie zmieniaj aktywnego pola podczas dyktowania.

Do lokalnej AI, PDF i sprawdzania dostępności dyktowania zainstaluj programy pomocnicze według sekcji **Linux i Codex**. Przełącznik połączenia z Codexem może pozostać wyłączony. Potrzebne są odpowiednio działająca lokalna Ollama z modelem `qwen2.5:7b-instruct`, `pdftotext` z Popplera oraz Clover Voice i `gdbus`. Model przygotuj wcześniej. Dodatek nie pobiera modeli. Brak Ollamy kończy operację lokalną bez automatycznego przełączenia do chmury.

## Opcjonalna chmura OpenAI w wersji 1.4

Wersja 1.3.1 obsługuje wyłącznie lokalny model. Po aktualizacji rozszerzenia i pomocnika do wersji 1.4.0 przyciski **Wyślij do OpenAI · GPT-6 Luna** i **Wyślij cel do OpenAI · GPT-6 Luna** korzystają z płatnego API. Przed wysłaniem sprawdź tekst i [zakres przekazywanych danych](PRIVACY.md). Przyciski lokalne nadal wymagają Ollamy.

Zainstaluj programy pomocnicze dla Linuksa z tego samego wydania co rozszerzenie. Pomocnik sprawdza prywatny plik `~/.config/clover-portals/luna-source`. Wartość `home-env` wybiera wpis `OPENAI_API_KEY` z `~/.env`. Wartość `dedicated` wybiera wpis z `~/.config/clover-portals/openai.env`. Ustaw uprawnienia 700 katalogu i 600 plików. Usuń plik wyboru źródła, aby wyłączyć połączenie. Nie wklejaj klucza do czatu ani repozytorium.

Osobne okno do analizy tekstu i PDF można uruchomić po instalacji pomocników i PyQt5 poleceniem `python3 -IB native-host/luna_panel.py`. Wymaga powyższej konfiguracji API. Działa również z dotychczasową wersją Firefoksa bez zmiany jej przycisków.

## Tłumaczenie i pomoc AI

**Cała strona.** Wybierz ikonę tłumaczenia lub polecenie tłumaczenia w menu Firefoksa. Ustaw angielski → polski lub inną dostępną parę. Firefox tłumaczy lokalnie i może pobrać pliki językowe. Osobny [pakiet przycisku na pasek adresu](toolbar/README.md#po-polsku) ułatwia znalezienie tej funkcji. Panel rozszerzenia nie klika w elementy interfejsu przeglądarki. [Instrukcja Mozilli](https://support.mozilla.org/pl/kb/website-translation).

**Język i AI.** Rozpoznawanie języka działa na żądanie na zwykłych stronach HTTPS. Na zapisanym portalu zaznacz fragment i wybierz **Wczytaj zaznaczenie** albo wklej ręcznie do 3000 znaków. Wybierz tłumaczenie, streszczenie, wyjaśnienie, analizę błędu lub plan działania. Ustaw język odpowiedzi. Lista 16 języków dotyczy polecenia dla AI. Dostępne pary tłumaczenia strony wybiera się w samym Firefoksie.

**Podgląd.** Przeczytaj szkic i usuń dane osobiste lub poufne przed skopiowaniem. Polecenie nie trafia automatycznie do modelu, terminala ani otwieranego portalu. Schowek może zachować historię. Panel nie odczytuje zaznaczenia z formularzy, edytorów ani ramek. Niektóre aplikacje mogą wymagać ręcznego wklejenia tekstu.

## Gdzie można go używać?

| Portal | Jak zacząć | Co można sprawdzić |
|---|---|---|
| GitHub, GitLab.com, Codeberg, Bitbucket Cloud | Wybierz gotowy skrót | Przejdź do projektu i poszukaj odnośnika do ustawień. |
| ChatGPT, Claude, Gemini, Hugging Face, MDN, Stack Overflow | Wybierz gotowy skrót | Otwórz serwis bez przekazywania mu danych z innej strony. |
| WordPress, hosting, NAS, CRM | Dodaj adres własnej instalacji | Otwórz serwer i sprawdź obecność typowych elementów menu. |
| Gitea, Forgejo, własny GitLab | Zapisz adres pod Gitea / Forgejo | Sprawdź widoczność nawigacji na swojej instancji. |
| Nextcloud, Grafana, Home Assistant | Dodaj własny adres | Rozpoznaj pole logowania, kodu, menu lub otwarte okno. |
| Proxmox VE i routery, np. FunBox | Dodaj HTTPS i odpowiedni port | Sprawdź standardowe elementy panelu. Jeśli Firefox zgłosi problem z certyfikatem, przerwij logowanie. |
| Inna zaufana strona | Użyj pozycji HTTPS | Sprawdź, czy standardowe reguły rozpoznają elementy strony. |

Pierwszych dziesięć serwisów mają gotowe adresy. Pozostałe pozycje to miejsca na Twoje skróty. Wszystkie korzystają z tych samych reguł rozpoznawania HTML. Dodatek nie sprawdza poprawności hasła, zalogowania, uprawnień administratora ani wyniku operacji. Nie klika na stronie i nie usuwa repozytoriów.

## Instalacja w Firefoksie

**Clover Portals 1.4.0 ma podpis Mozilli** i jest dystrybuowany poza publicznym katalogiem AMO. Wersja desktopowa wymaga Firefoksa 142 lub nowszego.

1. Pobierz [podpisany plik XPI](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/download/v1.4.0/clover-portals-1.4.0.xpi) i [sumy SHA-256](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/download/v1.4.0/SHA256SUMS). W Linuksie możesz wykonać `sha256sum --ignore-missing -c SHA256SUMS` w katalogu pobierania.
2. Jeśli masz tymczasową kopię, zakończ jej działanie w `about:debugging#/runtime/this-firefox` lub przy najbliższym zwykłym restarcie Firefoksa. Zachowaj włączoną weryfikację podpisów.
3. Otwórz pobrany XPI w Firefoksie. Możesz też wybrać `about:addons` → koło zębate → **Zainstaluj dodatek z pliku**. Sprawdź uprawnienia, wybierz **Dodaj** i potwierdź, że Clover Portals jest włączony.
4. W zwykłej karcie otwórz menu rozszerzeń i wybierz **Clover Portals**. W sekcji **Opcje → Moje portale HTTPS** możesz wpisać np. `https://cloud.example.org` lub `https://virtual.example.org:8006`. Wpisz tylko protokół, host i ewentualny port. Adres zapisuje się lokalnie.
5. Otwórz właściwą stronę i sprawdź kartę. W razie przekierowania do logowania wróć po weryfikacji do swojego portalu. Hasła i kody pozostają po Twojej stronie.

Aktualizacje instaluj ręcznie z [kolejnych wydań](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/latest). Paczka ZIP służy wyłącznie do [testów tymczasowych](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/). Archiwum „Source code” zawiera projekt i pomocniki dla Linuksa.

## Linux i Codex

Jeśli chcesz używać terminala lub Codexa, pobierz cały projekt. W jego katalogu uruchom jako użytkownik pulpitu z Pythonem 3.10 lub nowszym

```sh
python3 -IB native-host/install.py
python3 -IB native-host/install.py --check
```

W dodatku włącz **Opcje → Linux i Codex**. Wtedy inne programy działające na Twoim koncie systemowym mogą otworzyć zapisany skrót i odczytać ostatni wynik. Korzystaj z jednego profilu jednocześnie.

```sh
~/.local/bin/clover-portals open github
# Teraz sprawdź wybraną kartę w panelu dodatku.
~/.local/bin/clover-portals status
```

Wynik zawiera nazwę skrótu, rodzaj widocznego elementu i informację o podświetleniu. `idle` oznacza brak świeżego wyniku. Stan wygasa po maksymalnie dwóch minutach, a także po zmianie karty, wykrytej nawigacji lub wyłączeniu połączenia. [Opis prywatności](PRIVACY.md) wyjaśnia zakres uprawnień.

Aby dodać umiejętność Codexa, skopiuj katalog `skills/firefox-portals` do katalogu umiejętności użytkownika. Poniższe polecenie zachowuje istniejącą instalację.

```sh
mkdir -p "$HOME/.agents/skills"
test -e "$HOME/.agents/skills/firefox-portals" || cp -R skills/firefox-portals "$HOME/.agents/skills/"
```

Przykładowe polecenie dla Codexa brzmi „Użyj $firefox-portals, otwórz GitHub i wyjaśnij wynik sprawdzenia mojej karty”.

## Gdy zwykły konektor nie widzi Firefoksa

W KDE można skorzystać z opcjonalnego narzędzia AT-SPI do wczytania dodatku. Wymaga Pythona z GI i Atspi 2.0 oraz zgodnego okna wyboru pliku KDE po polsku lub angielsku. Pozostaw widoczną kartę `about:debugging#/runtime/this-firefox`. Z katalogu sprawdzonego projektu wykonaj

```sh
/usr/bin/python3 -IB scripts/load_atspi.py
/usr/bin/python3 -IB scripts/load_atspi.py --load
```

Pierwsze polecenie sprawdza gotowość. Drugie buduje ZIP i próbuje go wczytać. Jeśli chcesz tymczasowo włączyć dostępność pulpitu, do drugiego polecenia dodaj `--enable-temporarily`. Narzędzie przywraca poprzedni stan po zwykłym zakończeniu i obsługiwanym błędzie. Po wymuszonym przerwaniu sprawdź ustawienia. W razie niezgodnego okna wskaż ZIP ręcznie. Narzędzie nie obsługuje formularzy serwisów.

## Najczęstsze problemy

- **Brak dopasowania**. Sprawdź protokół, domenę i port. Ukryte menu, ramki, nietypowe kontrolki, inny język lub kilka podobnych przycisków mogą uniemożliwić wskazanie ustawień.
- **Brak połączenia z terminalem**. Sprawdź przełącznik i uprawnienia użytkownika. Wersje Flatpak i Snap mogą wymagać dodatkowej obsługi Native Messaging.
- **Dodatek zniknął po restarcie**. Sprawdź, czy w aktywnym profilu zainstalowano podpisany XPI. Instalacja testowa z ZIP wygasa po restarcie.
- **Odinstalowanie**. Wyłącz połączenie, usuń rozszerzenie z Firefoksa i wykonaj `python3 -IB native-host/install.py --remove` z tego samego wydania. Instalator pozostawia zmodyfikowane pliki i datowane kopie poprzednich wersji.

Wersję 1.3 sprawdzono na syntetycznych stronach i w osobnym profilu Firefox ESR na lokalnej makiecie. Nie potwierdzono każdego serwisu na zalogowanym koncie. [Budowanie i testy](README.md#build-and-test) · [Licencja MPL 2.0](LICENSE)

## Podpis Mozilli

Do stałej instalacji potrzebny jest podpisany plik XPI. Opiekun projektu może [sprawdzić pakiet i zgłosić go do podpisu poza katalogiem](README.md#signing-for-self-distribution) po założeniu konta AMO i akceptacji umowy. Zwykła paczka ZIP pozostaje wersją testową. Nie udostępniaj kluczy w repozytorium ani na czacie.
