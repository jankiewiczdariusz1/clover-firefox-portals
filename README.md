# Clover Portals

**[Polski](README.pl.md) · [Download](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/latest) · [Codex skill](skills/firefox-portals/SKILL.md) · [Privacy](PRIVACY.md)**

Find settings in a Firefox tab that you already use. Open a repository, click the clover icon and choose **Portals → Check tab and show settings**. When the extension finds one unambiguous settings control, it highlights it for five seconds. You decide whether to click.

The popup works on its own in English and Polish. The optional Linux bridge lets a local assistant open a saved shortcut and report the last check. This project is separate from [Clover Firefox Government Services](https://github.com/jankiewiczdariusz1/clover-firefox-government-services). Neither extension needs the other.

## Contact forms

On a saved HTTPS site, open **Forms → Suggest fields**. Review the origin. Type into the preview or choose **Paste contact details** and **Match to preview**. Use one pair per line, for example `First name: Ada` and `City: Warsaw`. Select each desired field, choose **Fill selected** and review the result. You control submission. **Undo** clears unchanged entries in this document. The site can react to every edit immediately. Undo cannot recall data already saved by a site.

Matching uses local English and Polish rules for labels, types and autocomplete. The preview expires after two minutes. Only empty visible contact inputs in same-origin top-level forms qualify. There are exclusions for passwords, verification, payment fields and consent controls. Check the mapping and never supply secrets.

## Page assistance and local AI

- **Portals → Check errors** offers model-free hints for recognised visible messages and invalid fields. **Ask local AI** uses your goal and generic control categories to highlight a unique match for eight seconds. You make every click.
- **Language & AI → Read article** previews visible article or main text on a saved portal. **AI · PDF and voice** opens a review tab for typed or imported text. Choose a text PDF up to 8 MiB. Review up to 20 pages and 8,000 characters, remove secrets and choose **Run locally**. Scans require separate OCR. Compare model output to the source.
- **Clover Voice** checks dictation availability and focuses the preview. On KDE with Clover Voice running, press **Ctrl+Alt+D** to start and again to finish. Keep the field focused. **Esc** cancels.
- Install the Linux helpers below. The CLI switch can stay off. Use local Ollama with `qwen2.5:7b-instruct` already installed for AI, Poppler's `pdftotext` for PDFs and `gdbus` for Clover Voice status. No model download or cloud fallback is built into the extension.

## Optional OpenAI cloud in version 1.4

Version 1.3.1 supports local inference only. With the 1.4.0 extension and helper, **Send to OpenAI** and **Send goal to OpenAI** use the paid GPT-6 Luna API. Check the [data sent](PRIVACY.md) first. Local actions stay local.

Install the Linux helpers from the same release as the extension. To opt in, set `~/.config/clover-portals/luna-source` to `home-env` to read `OPENAI_API_KEY` from `~/.env` or `dedicated` to read it from `~/.config/clover-portals/openai.env`. Set directory mode 700 and file mode 600. Remove the source selector to disable. Never paste an API key in chat or commit it.

With the helpers, API configuration and PyQt5 installed, run `python3 -IB native-host/luna_panel.py` for a standalone Polish review window for text and PDF files. This desktop option also works while the browser is running the previous extension version.

## Translate a page or prepare an AI prompt

- **Full page** · Click the Firefox translation icon or choose Translate page in Firefox's menu. Pick English → Polish or another available pair. Firefox handles translation locally and can download language files. The [optional Linux toolbar style](toolbar/README.md) makes the browser button more visible. Install it separately. The popup cannot click browser chrome. See [Mozilla's guide](https://support.mozilla.org/en-US/kb/website-translation).
- **Language & AI** · Detect the language of a regular HTTPS tab on request. For AI, select a passage on a saved portal and press **Use selection**, or paste up to 3,000 characters yourself. Pick translation, summary, plain explanation, error diagnosis or next steps. Choose one of 16 reply languages. This choice controls the draft only. Firefox's own translation list is independent.
- **Review first** · Edit the preview, remove personal or sensitive information and copy only if appropriate. Preview creates a draft without calling a model. The clipboard and its history may retain copied content. The CLI cannot read the draft. Opening a shortcut does not include text.

[Download the toolbar](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/download/v1.4.0/clover-translate-toolbar-1.4.0.zip) · [Signed extension for desktop Firefox](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/download/v1.4.0/clover-portals-1.4.0.xpi) · [Skill ZIP](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/download/v1.4.0/firefox-portals-skill-1.4.0.zip)

## Which sites work?

| Site | Setup | What to expect |
|---|---|---|
| GitHub, GitLab.com, Codeberg, Bitbucket Cloud | Built in | Open the home page and inspect a selected page on the exact origin. On a project page, look for a visible Settings link. |
| ChatGPT, Claude, Gemini, Hugging Face, MDN, Stack Overflow | Built in | Open home pages. No prompt, code or URL is transferred between sites. |
| WordPress, hosting, NAS and CRM | Add a trusted HTTPS origin | Open a saved administration site. Menu visibility depends on the product. |
| Nextcloud, Grafana, Home Assistant | Save your HTTPS origin | Open that server. Recognise common form, navigation and dialog elements. |
| Proxmox VE, router such as FunBox | Save the management origin with its port | Identify standard HTML controls. Stop if Firefox reports a certificate problem. |
| Gitea, Forgejo, self-hosted GitLab | Use the Forge slot | Use the same checks on your own instance. |
| Another trusted web app | One custom HTTPS slot | Try the generic check. No automatic discovery or sign-in. |

Ten public origins are preset. Other names are configurable shortcuts. All use the same DOM checks. There are no vendor APIs, account-specific workflows or automatic deletion actions. The extension cannot determine that you are signed in, that you have admin rights, or that a change succeeded.

## Installation

**Clover Portals 1.4.0 is signed by Mozilla** and distributed outside the public AMO directory. Requires Firefox 142 or newer on desktop.

1. Download the [signed XPI](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/download/v1.4.0/clover-portals-1.4.0.xpi) and [SHA256SUMS](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/download/v1.4.0/SHA256SUMS). On Linux run `sha256sum --ignore-missing -c SHA256SUMS` in the download folder.
2. Unload any temporary copy through `about:debugging#/runtime/this-firefox` or restart when convenient. Open the XPI in Firefox or choose `about:addons` → gear icon → **Install Add-on From File**. Review the permissions and choose **Add**. Keep signature checks enabled.
3. Open an ordinary HTTPS tab and find **Clover Portals** under Extensions. Select a shortcut or use **Options → My HTTPS portals**. Enter an origin such as `https://cloud.example.org` or `https://virtual.example.org:8006`. Do not enter a login path, account name or token.
4. Visit the page you want to check. Click the extension and the check button. If several controls match, none is highlighted. The settings check only highlights a control. Form entry requires a separate preview and selection.

Install updates manually from [new releases](https://github.com/jankiewiczdariusz1/clover-firefox-portals/releases/latest). The unsigned ZIP is for [temporary development installs](https://extensionworkshop.com/documentation/develop/temporary-installation-in-firefox/). The GitHub *Source code* archive includes the Linux helpers.

### Linux bridge and Codex

These steps are optional. Use a standard Linux desktop Firefox installation, Python 3.10+ and a regular user with a private runtime directory. From a reviewed copy of this repository run

```sh
python3 -IB native-host/install.py
python3 -IB native-host/install.py --check
```

Turn on **Options → Linux and Codex** in the popup. Any process running under your Linux user can now request an allowed shortcut or read the latest coarse result. There is one bridge per user. Use it with one Firefox profile at a time.

```sh
~/.local/bin/clover-portals open github
# In Firefox, visit the intended page and run the check from the popup.
~/.local/bin/clover-portals status
```

An example result is `{"ok":true,"portal":"github","state":"navigation","highlighted":true}`. An `idle` response means no fresh check. The result expires after two minutes or earlier on tab changes, detected navigation or disabling the bridge. The command accepts only `status` and `open KEY`. Keys are `chatgpt`, `claude`, `gemini`, `huggingface`, `mdn`, `stackoverflow`, `wordpress`, `hosting`, `nas`, `crm`, `github`, `gitlab`, `codeberg`, `bitbucket`, `router`, `nextcloud`, `proxmox`, `forge`, `grafana`, `homeassistant` and `custom`.

To add the [Codex skill](skills/firefox-portals/SKILL.md), copy its directory to your user skills folder. The following example skips an existing installation.

```sh
mkdir -p "$HOME/.agents/skills"
test -e "$HOME/.agents/skills/firefox-portals" || cp -R skills/firefox-portals "$HOME/.agents/skills/"
```

Try `Use $firefox-portals to open GitHub and explain the latest check.` A browser-only user does not need Codex, a native host or a terminal.

### Optional KDE accessibility helper

If the usual browser integration cannot see Firefox, you can explicitly opt into AT-SPI assistance for loading the extension. It needs Python GI with Atspi 2.0, a KDE file chooser and an English or Polish desktop. Keep the **This Firefox** debugging tab open and visible. Run from a reviewed checkout

```sh
/usr/bin/python3 -IB scripts/load_atspi.py
/usr/bin/python3 -IB scripts/load_atspi.py --load
```

The first command checks readiness. The second builds this project and selects its ZIP using the accessibility interface. If desktop accessibility is off, add `--enable-temporarily` to the second command only if you agree to enable it for this operation. The helper restores the previous flag on normal exit and handled failures. If interrupted forcibly, check the desktop setting. Close unrelated file pickers first. Use the manual ZIP path when the desktop, language or chooser differs. This helper never operates a portal.

## Troubleshooting

| Symptom | Check |
|---|---|
| Unsupported page | Match scheme, host and port. Single sign-on may switch domains. Return to the trusted portal after authentication. |
| No highlighted link | Settings may be hidden in a menu, in another language, in an iframe or shadow tree, or unavailable for your role. Open the menu and retry if it remains visible. |
| Local host unavailable | Check the switch and install command with the same desktop user. Sandboxed Firefox distributions such as Snap and Flatpak can require additional Native Messaging setup. |
| Missing after restart | Temporary installations expire. Install the signed XPI in your active profile. |

Disable the switch before uninstalling. Run `python3 -IB native-host/install.py --remove` to remove matching host files. Remove the extension in Firefox. Backups of previous host files, if any, remain under the user's control.

## Build and test

Use Python 3.10+, Node 22 and [web-ext](https://extensionworkshop.com/documentation/develop/getting-started-with-web-ext/). Run tests as a non-root Linux user.

```sh
python3 -IB scripts/build.py
node tests/check.js
python3 -IB tests/check.py
npx --yes web-ext@10.9.0 lint --source-dir extension
# Optional isolated Firefox test with an installed web-ext executable
python3 -IB tests/firefox.py "$(command -v web-ext)" "$(command -v firefox-esr)"
```

The browser integration test uses a temporary profile, a loopback fixture and a test-only grant for that fixture. It checks the native connection, language detection, popup draft, excluded form text, highlighting and a mock toolbar. Run `python3 -IB scripts/release.py` to package all three release ZIPs. It does not simulate the production toolbar gesture or certify any live portal, router or KDE configuration. The package uses an explicit file list and reproducible ZIP metadata.

## Adding a portal

Try the custom slot first. To propose a built-in shortcut, provide a public HTTPS origin and a minimal synthetic example of the visible navigation. Update `extension/catalog.js`, `native-host/portals.py`, tests, docs and the skill together. Keep the output vocabulary small. See [reporting guidance](SECURITY.md). Licensed under [MPL 2.0](LICENSE).

## Signing for self-distribution

Maintainers can run `python3 -IB scripts/release.py` then `python3 -IB scripts/sign.py` with Mozilla web-ext on PATH. This checks package consistency and lints the extension. Only `--submit` requests [unlisted signing](https://extensionworkshop.com/documentation/develop/web-ext-command-reference/#web-ext-sign). For CLI submission the owner must complete AMO onboarding and provide `WEB_EXT_API_KEY` and `WEB_EXT_API_SECRET` privately through the environment. Never commit keys. Only distribute the signed XPI after Mozilla approval and separate installation testing. Alternatively upload the ZIP via the AMO Developer Hub and select self-distribution. The normal ZIP remains unsigned. Save the approved file as `dist/clover-portals-VERSION.xpi` using the manifest version and run `python3 -IB scripts/release.py --include-signed`. This checks payload consistency and includes the XPI in the checksums. Firefox verifies the signature during installation.

The optional browser integration test also supports `CLOVER_TEST_LOCAL=1` with ReportLab, Poppler and the local model installed. It exercises a synthetic PDF through the review tab without using a microphone.
