"use strict";
// Called only after a toolbar gesture. No form values or page strings leave this script.
(async () => {
  const {config} = await browser.storage.local.get("config");
  const portal = Portals.match(location.href, config);
  if (!portal || window.top !== window) return null;
  const visible = node => node.getClientRects().length > 0 &&
    getComputedStyle(node).visibility === "visible" && !node.closest('[hidden],[inert],[aria-hidden=true]');
  const any = selector => Array.from(document.querySelectorAll(selector)).some(visible);
  function stage() {
    if (any('dialog[open],[role="dialog"],[role="alertdialog"]')) return "dialog";
    if (any('input[autocomplete="one-time-code"],input[name="otp"],input[name="app_otp"]'))
      return "verification";
    if (any('input[type="password"],input[autocomplete="username"]')) return "login";
    if (/(^|\/)(settings|preferences|profile\/settings)(\/|$)/i.test(location.pathname))
      return "settings";
    if (any('nav,[role="navigation"],[role="menu"]')) return "navigation";
    return "page";
  }
  const state = stage();
  const labels = /^(settings|ustawienia|preferences|preferencje|configuration|konfiguracja|project settings|ustawienia projektu|repository settings|ustawienia repozytorium|user settings|ustawienia użytkownika|site settings|administration settings|ustawienia administracyjne)$/i;
  function find() {
    const found = [];
    for (const el of document.querySelectorAll('nav a,nav button,[role="navigation"] a,[role="menuitem"],[role="tab"],a[aria-label],button[aria-label],a[href$="/settings"]')) {
      if (!visible(el) || el.closest('form,article,[contenteditable=true]')) continue;
      const label = (el.getAttribute("aria-label") || el.textContent).trim().replace(/\s+/g," ");
      if (!labels.test(label)) continue;
      if (el.hasAttribute("href")) {
        try {
          const u = new URL(el.getAttribute("href"), document.baseURI);
          if (u.origin !== location.origin || u.protocol !== "https:") continue;
        } catch { continue; }
      }
      found.push(el);
      if (found.length > 1) return null;
    }
    return found[0] || null;
  }
  const candidate = ["page","navigation"].includes(state) ? find() : null;
  if (candidate) {
    candidate.scrollIntoView({block:"center", behavior:"instant"});
    candidate.animate([{outline:"4px solid #ed8500",outlineOffset:"3px"},
      {outline:"4px solid #ed8500",outlineOffset:"3px"}],{duration:5000});
  }
  return {portal, state, highlighted:!!candidate};
})();
