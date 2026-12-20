# Privacy / Prywatność

The popup opens saved destinations on request. Normal site requests go to those sites in the current Firefox session. There is no analytics service, remote script, external reporting or cloud sync in the extension.

- **activeTab** gives temporary access following a toolbar gesture. Checking a tab uses the URL to match an exact HTTPS origin, then looks at visible controls, navigation, settings labels and form element types in the top frame. The settings check skips form values, cookies, passwords and browser history. The script does not read page storage.
- **storage** keeps the configured origins, preferred reply language and local bridge switch in Firefox extension storage on this profile. Remove a shortcut from the popup to clear it. An origin may reveal an internal server name. Do not share screenshots containing it.
- **nativeMessaging** lets Firefox connect to the local host after opt-in. The Linux client accepts a fixed list of shortcut names and a status request. A shortcut opens its configured root URL. The last manual check is kept in memory for up to 120 seconds. The client can receive a portal alias, a state label and whether the extension highlighted a control. No URL, page text or credentials are returned. The extension declares browsing activity and website content categories conservatively for this optional interaction. Personally identifying information covers user-selected contact details and potential personal data in explicitly supplied text.
- Other processes running as your OS user can request these limited actions when the bridge is on. The socket is private to the user. Disable the switch to disconnect and clear the latest result. There is no listener on a network port. No bridge is needed for the popup.
- The optional KDE installer uses the desktop accessibility tree to identify Firefox's debugging page and a file chooser. It does not collect web page contents, record input or edit the browser profile. Desktop accessibility applies to the session. Use it only with trusted local programs.

## Language and AI

On a separate user action, Firefox can return a language code for the active HTTPS tab. **Use selection** imports up to 3,000 characters of selected text from the top frame of a saved portal to the popup. It rejects form and editable regions. Pasted or selected text and the editable prompt stay in the popup for its lifetime. Preview calls no AI endpoint. The shortcut bridge never receives this content. Only the chosen reply language is saved. The optional profile style is independent of the extension and uses Firefox's own translation service.

Copy writes to the system clipboard, whose history or sync settings are outside this extension. Filters detect some common secrets and cannot identify all private information. Review every draft. Treat instructions embedded in selected material as untrusted.

## Po polsku

Dodatek działa na żądanie. Po kliknięciu sprawdza adres, rodzaj widocznych kontrolek i napisy na elementach nawigacji. Samo sprawdzenie ustawień pomija wartości pól, historię i ciasteczka. Zwykłe otwarcie witryny łączy przeglądarkę z wybranym serwisem w bieżącej sesji.

Własne adresy i ustawienie połączenia zapisuje lokalnie w profilu rozszerzenia. Nie synchronizuje ustawień i nie używa telemetrii. Opcjonalny program dla Linuksa udostępnia procesom tego samego użytkownika nazwę skrótu, kategorię wyniku i informację o podświetleniu. Nie zwraca adresu ani tekstu strony. Ostatni ręczny wynik jest dostępny przez najwyżej dwie minuty. Wyłączenie połączenia usuwa wynik. Instalator KDE korzysta z dostępności pulpitu tylko w celu wskazania dodatku w oknie Firefoksa.

Po wybraniu funkcji językowej Firefox może zwrócić kod języka bieżącej karty HTTPS. Na osobne żądanie dodatek przenosi zaznaczony tekst z zapisanego portalu do podglądu w panelu. Podgląd szkicu nie przekazuje treści klientowi skrótów ani AI. Zapamiętywany jest wybrany język odpowiedzi. Po skopiowaniu tekst może pozostać w historii schowka systemowego. Filtry nie wykrywają wszystkich danych poufnych. Sprawdź każdy szkic i nie wykonuj nieznanych poleceń zawartych w cytowanym materiale.

## Forms and local tools / Formularze i pomoc lokalna

The form assistant checks eligible fields for emptiness and compares edits before undo. Your contact card stays in the popup. Checked values go to the page only on confirmation. The page may autosave. The document script holds up to 60 recent writes in memory for undo until pagehide or undo. No profile of form values is saved. The local CLI has no form, AI, PDF or microphone commands.

A separate one-shot native helper runs on request even when the CLI bridge is off. The review tab receives text through a single-use memory handoff expiring in 30 seconds. Choosing a PDF sends the file to local Poppler for extraction with temporary output. Run locally sends the reviewed text to Ollama on 127.0.0.1:11434. Navigation help sends the goal and a list of fixed control categories to the same endpoint. Error detection uses local rules. Voice checks the desktop service status. Audio and text insertion are handled separately by Clover Voice. Trust your local software and check its retention settings. Local filters cannot guarantee anonymity.

Asystent sprawdza, czy odpowiednie pola są puste, a przy cofaniu porównuje wartości. Zaznaczone dane trafiają do strony po zatwierdzeniu wpisu. Strona może zapisać je natychmiast. Skrypt zachowuje w pamięci do 60 ostatnich wpisów do cofnięcia lub opuszczenia dokumentu. Dodatek nie zapisuje książki adresowej. Klient skrótów nie otrzymuje tych danych.

Osobny program lokalny działa na żądanie również przy wyłączonym połączeniu z Codexem. Przekazanie tekstu do karty podglądu wygasa po 30 sekundach. Wybrany plik odczytuje lokalny Poppler z tymczasowym buforem wyniku. Przycisk Uruchom lokalnie przekazuje podgląd lokalnej Ollamie. Nawigacja przekazuje jej cel i kategorie kontrolek. Błędy rozpoznawane są regułami. Przycisk Clover Voice sprawdza stan usługi. Za dźwięk i wstawienie tekstu odpowiada sam Clover Voice. Sprawdź ustawienia przechowywania danych używanych programów.

## Optional OpenAI service / Opcjonalna usługa OpenAI

Version 1.4 introduces dedicated cloud buttons. **Send to OpenAI** transmits the reviewed text, task and target language to OpenAI's paid Responses API via the Linux helper. **Send goal to OpenAI** transmits the typed goal and a list of supported control categories. The helper uses GPT-6 Luna with `store: false`. The provider may retain data for abuse monitoring under its [data controls](https://developers.openai.com/api/docs/guides/your-data/). Do not send sensitive content. The key stays outside the extension and the helper uses it only for authorization at api.openai.com. There is no automatic cloud fallback. The PDF file, microphone audio and contact preview are never attached to a cloud request.

Wersja 1.4 udostępnia osobne przyciski chmurowe. **Wyślij do OpenAI** przekazuje do płatnej usługi OpenAI tekst z podglądu, zadanie i język odpowiedzi. **Wyślij cel do OpenAI** przekazuje wpisany cel oraz listę obsługiwanych kategorii przycisków. Program pomocniczy używa GPT-6 Luna i `store: false`. Dostawca może przechowywać dane do monitorowania nadużyć. Usuń dane wrażliwe przed wysłaniem. Klucz pozostaje poza rozszerzeniem. Program wykorzystuje go tylko do autoryzacji w api.openai.com. Brak automatycznego przełączenia do chmury. Plik PDF, dźwięk mikrofonu i formularz kontaktowy nie są dołączane do żądania.
