# Privacy / Prywatność

The popup opens saved destinations on request. Normal site requests go to those sites in the current Firefox session. There is no analytics service, remote script, external reporting or cloud sync in the extension.

- **activeTab** gives temporary access following a toolbar gesture. Checking a tab uses the URL to match an exact HTTPS origin, then looks at visible controls, navigation, settings labels and form element types in the top frame. It never requests values of form fields, cookies, passwords or browser history. The script does not read page storage.
- **storage** keeps the configured origins, preferred reply language and local bridge switch in Firefox extension storage on this profile. Remove a shortcut from the popup to clear it. An origin may reveal an internal server name. Do not share screenshots containing it.
- **nativeMessaging** lets Firefox connect to the local host after opt-in. The Linux client accepts a fixed list of shortcut names and a status request. A shortcut opens its configured root URL. The last manual check is kept in memory for up to 120 seconds. The client can receive a portal alias, a state label and whether the extension highlighted a control. No URL, page text or credentials are returned. The extension declares browsing activity and website content categories conservatively for this optional interaction.
- Other processes running as your OS user can request these limited actions when the bridge is on. The socket is private to the user. Disable the switch to disconnect and clear the latest result. There is no listener on a network port. No bridge is needed for the popup.
- The optional KDE installer uses the desktop accessibility tree to identify Firefox's debugging page and a file chooser. It does not collect web page contents, record input or edit the browser profile. Desktop accessibility applies to the session. Use it only with trusted local programs.

## Language and AI

On a separate user action, Firefox can return a language code for the active HTTPS tab. **Use selection** imports up to 3,000 characters of selected text from the top frame of a saved portal to the popup. It rejects form and editable regions. Pasted or selected text and the editable prompt stay in the popup for its lifetime. No AI endpoint is called. The native host never receives this content. Only the chosen reply language is saved. The optional profile style is independent of the extension and uses Firefox's own translation service.

Copy writes to the system clipboard, whose history or sync settings are outside this extension. Filters detect some common secrets and cannot identify all private information. Review every draft. Treat instructions embedded in selected material as untrusted.

## Po polsku

Dodatek działa na żądanie. Po kliknięciu sprawdza adres, rodzaj widocznych kontrolek i napisy na elementach nawigacji. Nie odczytuje wartości formularzy, haseł, kodów, historii ani ciasteczek. Zwykłe otwarcie witryny łączy przeglądarkę z wybranym serwisem w bieżącej sesji.

Własne adresy i ustawienie połączenia zapisuje lokalnie w profilu rozszerzenia. Nie używa chmury ani telemetrii. Opcjonalny program dla Linuksa udostępnia procesom tego samego użytkownika nazwę skrótu, kategorię wyniku i informację o podświetleniu. Nie zwraca adresu ani tekstu strony. Ostatni ręczny wynik jest dostępny przez najwyżej dwie minuty. Wyłączenie połączenia usuwa wynik. Instalator KDE korzysta z dostępności pulpitu tylko w celu wskazania dodatku w oknie Firefoksa.

Po wybraniu funkcji językowej Firefox może zwrócić kod języka bieżącej karty HTTPS. Na osobne żądanie dodatek przenosi zaznaczony tekst z zapisanego portalu do podglądu w panelu. Fragment i szkic nie są zapisywane przez dodatek ani przekazywane klientowi lokalnemu lub AI. Zapamiętywany jest wybrany język odpowiedzi. Po skopiowaniu tekst może pozostać w historii schowka systemowego. Filtry nie wykrywają wszystkich danych poufnych. Sprawdź każdy szkic i nie wykonuj nieznanych poleceń zawartych w cytowanym materiale.
