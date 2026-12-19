# Privacy / Prywatność

The popup opens saved destinations on request. Normal site requests go to those sites in the current Firefox session. There is no analytics service, remote script, external reporting or cloud sync in the extension.

- **activeTab** gives temporary access following a toolbar gesture. Checking a tab uses the URL to match an exact HTTPS origin, then looks at visible controls, navigation, settings labels and form element types in the top frame. It never requests values of form fields, cookies, passwords or browser history. The script does not read page storage.
- **storage** keeps the configured origins and the local bridge switch in Firefox extension storage on this profile. Remove a shortcut from the popup to clear it. An origin may reveal an internal server name. Do not share screenshots containing it.
- **nativeMessaging** lets Firefox connect to the local host after opt-in. The Linux client accepts a fixed list of shortcut names and a status request. A shortcut opens its configured root URL. The last manual check is kept in memory for up to 120 seconds. The client can receive a portal alias, a state label and whether the extension highlighted a control. No URL, page text or credentials are returned. The extension declares browsing activity and website content categories conservatively for this optional interaction.
- Other processes running as your OS user can request these limited actions when the bridge is on. The socket is private to the user. Disable the switch to disconnect and clear the latest result. There is no listener on a network port. No bridge is needed for the popup.
- The optional KDE installer uses the desktop accessibility tree to identify Firefox's debugging page and a file chooser. It does not collect web page contents, record input or edit the browser profile. Desktop accessibility applies to the session. Use it only with trusted local programs.

## Po polsku

Dodatek działa na żądanie. Po kliknięciu sprawdza adres, rodzaj widocznych kontrolek i napisy na elementach nawigacji. Nie odczytuje wartości formularzy, haseł, kodów, historii ani ciasteczek. Zwykłe otwarcie witryny łączy przeglądarkę z wybranym serwisem w bieżącej sesji.

Własne adresy i ustawienie połączenia zapisuje lokalnie w profilu rozszerzenia. Nie używa chmury ani telemetrii. Opcjonalny program dla Linuksa udostępnia procesom tego samego użytkownika nazwę skrótu, kategorię wyniku i informację o podświetleniu. Nie zwraca adresu ani tekstu strony. Ostatni ręczny wynik jest dostępny przez najwyżej dwie minuty. Wyłączenie połączenia usuwa wynik. Instalator KDE korzysta z dostępności pulpitu tylko w celu wskazania dodatku w oknie Firefoksa.
