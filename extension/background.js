"use strict";
const host = "pl.clover.firefox_portals";
let port, retry, recent;
let enabled = false;
let ready = false;
function forget(id) {
  if (recent?.id === id) recent = null;
}
browser.tabs.onRemoved.addListener(forget);
browser.tabs.onUpdated.addListener((id, change) => {
  if (change.status === "loading" || change.url) forget(id);
});
browser.tabs.onActivated.addListener(() => { recent = null; });
browser.windows.onFocusChanged.addListener(id => {
  if (recent && id !== browser.windows.WINDOW_ID_NONE && recent.windowId !== id) recent = null;
});

async function openPortal(key) {
  const {config} = await browser.storage.local.get("config");
  const sites = Portals.catalog(config);
  if (!Object.hasOwn(sites, key) || (await browser.windows.getCurrent()).incognito)
    return {ok:false};
  await browser.tabs.create({url:sites[key]+"/"});
  return {ok:true, opened:key};
}
async function inspect() {
  recent = null;
  const [tab] = await browser.tabs.query({active:true,currentWindow:true});
  if (!tab || tab.incognito) return {ok:false};
  const {config} = await browser.storage.local.get("config");
  const portal = Portals.match(tab.url, config);
  if (!portal) return {ok:false};
  await browser.tabs.executeScript(tab.id,{file:"catalog.js",frameId:0});
  const [result] = await browser.tabs.executeScript(tab.id,{file:"probe.js",frameId:0});
  const [current] = await browser.tabs.query({active:true,currentWindow:true});
  if (!result || current?.id !== tab.id || current.url !== tab.url ||
      result.portal !== portal || !Portals.stages.includes(result.state)) return {ok:false};
  const summary = {ok:true, portal, state:result.state, highlighted:result.highlighted === true};
  if (enabled) {
    recent = {id:tab.id, windowId:tab.windowId, until:Date.now()+120000, summary};
    const until = recent.until;
    setTimeout(() => {
      if (recent?.until === until) recent = null;
    }, 120000);
  }
  return summary;
}
async function status() {
  if (!recent || Date.now() >= recent.until) {
    recent = null;
    return {ok:true, state:"idle"};
  }
  const [tab] = await browser.tabs.query({active:true,currentWindow:true});
  return tab && !tab.incognito && recent?.id === tab.id ?
    recent.summary : {ok:true, state:"idle"};
}
function connect() {
  if (!enabled || port) return;
  ready = false;
  const link = browser.runtime.connectNative(host);
  port = link;
  link.onMessage.addListener(async req => {
    if (!enabled || port !== link) return;
    if (req?.ready === true) {
      ready = true;
      return;
    }
    if (!ready || !Number.isSafeInteger(req?.id)) return;
    let result = {ok:false};
    try {
      if (req.action === "status") result = await status();
      if (req.action === "open" && Portals.keys.includes(req.key)) result = await openPortal(req.key);
    } catch { /* No page data in errors. */ }
    if (port === link) link.postMessage({id:req.id, result});
  });
  link.onDisconnect.addListener(() => {
    if (port !== link) return;
    port = null;
    ready = false;
    recent = null;
    if (enabled) retry = setTimeout(connect, 15000);
  });
}
function setBridge(on) {
  clearTimeout(retry);
  enabled = on === true;
  recent = null;
  if (enabled) connect();
  else {
    const old = port;
    port = null;
    ready = false;
    old?.disconnect();
  }
}
browser.runtime.onMessage.addListener((req, sender) => {
  if (sender.id !== browser.runtime.id || sender.url !== browser.runtime.getURL("popup.html")) return;
  return (async () => {
    if (req.action === "scan") return inspect();
    if (req.action === "open") return openPortal(req.key);
    if (req.action === "connection") return {enabled,connected:ready};
    if (req.action === "toggle") {
      await browser.storage.local.set({bridge:req.on === true});
      setBridge(req.on);
      return {enabled,connected:ready};
    }
    if (req.action === "forget") recent = null;
    return {ok:true};
  })();
});
browser.storage.local.get("bridge").then(({bridge}) => setBridge(bridge));

// Single-use in-memory handoff to the local review tab.
globalThis.cloverDrafts=new Map();
