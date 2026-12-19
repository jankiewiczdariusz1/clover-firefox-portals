"use strict";
// This file also runs in Firefox's isolated content script environment.
globalThis.Portals = (() => {
  const builtins = Object.freeze({
    github: "https://github.com",
    gitlab: "https://gitlab.com",
    codeberg: "https://codeberg.org",
    bitbucket: "https://bitbucket.org",
    chatgpt: "https://chatgpt.com",
    claude: "https://claude.ai",
    gemini: "https://gemini.google.com",
    huggingface: "https://huggingface.co",
    mdn: "https://developer.mozilla.org",
    stackoverflow: "https://stackoverflow.com"
  });
  const labels = Object.freeze({
    github: "GitHub", gitlab: "GitLab", codeberg: "Codeberg", bitbucket: "Bitbucket",
    chatgpt: "ChatGPT", claude: "Claude", gemini: "Gemini", huggingface: "Hugging Face",
    mdn: "MDN", stackoverflow: "Stack Overflow",
    wordpress: "WordPress", hosting: "cPanel / Plesk", nas: "NAS", crm: "CRM / ERP",
    router: "Router", nextcloud: "Nextcloud", proxmox: "Proxmox VE",
    forge: "Gitea / Forgejo", grafana: "Grafana", homeassistant: "Home Assistant",
    custom: "HTTPS"
  });
  const keys = Object.keys(labels);
  const local = keys.filter(k => !Object.hasOwn(builtins, k));
  const stages = ["page", "login", "verification", "dialog", "settings", "navigation"];
  function origin(value) {
    // Only an HTTPS origin. Never store a path, credentials or a query.
    if (typeof value !== "string" || value.length > 300 ||
        !/^https:\/\/(?:[a-z0-9.-]+|\[[0-9a-f:]+\])(?::[0-9]{1,5})?\/?$/i.test(value)) return null;
    try {
      const u = new URL(value);
      if (u.port === "0" || u.hostname.endsWith(".") || u.hostname.includes("..") ||
          u.hostname.startsWith(".") || u.origin.toLowerCase() !==
          value.toLowerCase().replace(/\/$/, "").replace(/:443$/, "")) return null;
      return u.origin;
    } catch { return null; }
  }
  function catalog(config) {
    const sites = {...builtins};
    for (const key of local) {
      const url = origin(config?.[key]);
      if (url && !Object.values(sites).includes(url)) sites[key] = url;
    }
    return sites;
  }
  function match(url, config) {
    try {
      const u = new URL(url);
      if (u.protocol !== "https:" || u.username || u.password) return null;
      return Object.entries(catalog(config)).find(([, site]) => site === u.origin)?.[0] || null;
    } catch { return null; }
  }
  return {builtins, labels, keys, local, stages, origin, catalog, match};
})();
