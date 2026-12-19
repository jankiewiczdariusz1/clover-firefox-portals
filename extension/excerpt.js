"use strict";
// A separate on-demand action. The selection never travels through Native Messaging.
(async () => {
  const {config} = await browser.storage.local.get("config");
  if (window !== window.top || !Portals.match(location.href, config)) return null;
  const blocked = 'input,textarea,select,option,form,[contenteditable],[role="textbox"],[role="searchbox"],[role="dialog"],dialog,[aria-hidden="true"],[hidden],script,style';
  if (document.designMode === "on" || document.activeElement?.closest(blocked)) return null;
  const selected = window.getSelection();
  if (!selected || selected.rangeCount !== 1 || selected.isCollapsed) return null;
  const range = selected.getRangeAt(0);
  const container = range.commonAncestorContainer;
  const parent = container.nodeType === 1 ? container : container.parentElement;
  if (!parent || parent.closest(blocked) || parent.getRootNode() !== document) return null;
  // Do not stringify a range that could cross a form or editor.
  for (const node of parent.querySelectorAll(blocked)) {
    if (range.intersectsNode(node)) return null;
  }
  const value = selected.toString().trim();
  if (!value || value.length > 3000) return null;
  return value;
})();
