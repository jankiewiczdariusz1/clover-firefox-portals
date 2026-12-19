#!/usr/bin/python3 -IB
"""Opt-in temporary installation assistant for Firefox + KDE (Polish / English).

Open about:debugging#/runtime/this-firefox yourself. Only the matching Firefox
button and a newly opened, empty KDE add-on chooser are eligible for actions.
This helper never interacts with a portal, login screen or the clipboard.
"""
import argparse
import contextlib
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build

TARGET = "about:debugging#/runtime/this-firefox"
TITLE = "Clover Portals"
LEGACY_TITLE = "Clover Firefox Portals"


def children(obj):
    for i in range(obj.get_child_count()):
        child = obj.get_child_at_index(i)
        if child:
            yield child


def walk(obj, depth=16, stop=()):
    yield obj
    if depth and obj.get_role_name() not in stop:
        for child in children(obj):
            yield from walk(child, depth-1, stop)


def single(seq, reason):
    found = list(seq)
    if len(found) != 1:
        raise SystemExit(reason)
    return found[0]


def is_picker(title):
    title = title.lower()
    return ("manifest.json" in title and
            ("debugowanie" in title or "debugging" in title) and
            (title.startswith("wybierz plik") or title.startswith("select") or
             title.startswith("choose")))


def is_load(label):
    return label.strip().rstrip(".…").lower() in (
        "tymczasowo wczytaj dodatek", "wczytaj tymczasowy dodatek", "load temporary add-on")


def wait_for(probe):
    for _ in range(40):
        result = probe()
        if result:
            return result
        time.sleep(.25)
    raise SystemExit("No confirmed result. Check the Firefox window before retrying.")


def change_status(Gio, GLib, load, allow_enable):
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)

    def call(method, args):
        value = bus.call_sync("org.a11y.Bus", "/org/a11y/bus", "org.freedesktop.DBus.Properties",
                              method, args, None, Gio.DBusCallFlags.NONE, 4000, None)
        return value.unpack()

    def enabled():
        return call("Get", GLib.Variant("(ss)", ("org.a11y.Status", "IsEnabled")))[0]

    def set_value(value):
        call("Set", GLib.Variant("(ssv)", ("org.a11y.Status", "IsEnabled", GLib.Variant("b", value))))
        if enabled() != value:
            raise SystemExit("Check desktop accessibility settings.")

    @contextlib.contextmanager
    def managed():
        initial = enabled()
        if not initial and not (load and allow_enable):
            raise SystemExit("Accessibility off. Enable it yourself or use --load --enable-temporarily.")
        try:
            if not initial:
                set_value(True)
            yield
        finally:
            if not initial:
                set_value(False)
    return managed()


def operate(A, load, update=False):
    desktop = A.get_desktop(0)
    A.set_timeout(2500, 4000)

    def shown(obj):
        return obj.get_state_set().contains(A.StateType.SHOWING)

    def pages():
        for app in children(desktop):
            if app.get_name().lower() not in ("firefox", "firefox esr", "firefox-esr"):
                continue
            for window in children(app):
                if window.get_role_name() != "frame":
                    continue
                for n in walk(window, stop=("document web", "menu bar", "page tab", "menu")):
                    if n.get_role_name() == "document web" and shown(n) and \
                            n.get_document_attribute_value("DocURL") == TARGET:
                        yield n

    def pickers():
        for app in children(desktop):
            if app.get_name() == "xdg-desktop-portal-kde":
                for dlg in children(app):
                    if dlg.get_role_name() == "dialog" and is_picker(dlg.get_name()):
                        yield dlg

    def press(button):
        if not button.get_state_set().contains(A.StateType.ENABLED) or \
                button.get_n_actions() < 1 or button.get_action_name(0).lower() != "press":
            raise SystemExit("Unexpected button state.")
        if not button.do_action(0):
            raise SystemExit("Firefox did not accept the action.")

    doc = single(wait_for(lambda: list(pages())), "Select one Firefox debugging tab.")
    def listed():
        return [n.get_parent() for n in walk(doc) if n.get_name() in (TITLE, LEGACY_TITLE)]

    def matches(item, path):
        names = {node.get_name() for node in walk(item)}
        return (item.get_role_name() == "list item" and
                "clover-firefox-portals@users.noreply.github.com" in names and
                str(path) in names)

    if listed() and not update:
        print("Already listed in Firefox.")
        return
    button = single((n for n in walk(doc) if n.get_role_name() == "button" and is_load(n.get_name())),
                    "Load button not identified.")
    if not load:
        print("Ready. No changes.")
        return
    if list(pickers()):
        raise SystemExit("An existing file chooser is open.")
    archive = build.build()
    if listed():
        item = single(listed(), "Ambiguous extension.")
        if matches(item, archive):
            print("This archive is already listed.")
            return
        if not any(matches(item, old) for old in archive.parent.glob("clover-firefox-portals-*.zip")):
            raise SystemExit("Cannot verify the previous temporary archive.")
    if doc.get_document_attribute_value("DocURL") != TARGET or not shown(doc):
        raise SystemExit("Firefox page changed.")
    press(button)
    dlg = single(wait_for(lambda: list(pickers())), "Ambiguous add-on picker.")
    controls = list(walk(dlg, stop=("table", "tree", "tree table", "list", "list box", "menu")))
    entry = single((n for n in controls if n.get_role_name() == "text" and
                    n.get_parent().get_name().strip().rstrip(":") in ("Nazwa", "Name", "File name") and
                    n.get_state_set().contains(A.StateType.EDITABLE)), "Choose the ZIP manually.")
    if A.Text.get_character_count(entry) != 0:
        raise SystemExit("File name is not empty. Please check the picker.")
    A.EditableText.set_text_contents(entry, str(archive))
    time.sleep(.4)
    if not is_picker(dlg.get_name()) or A.Text.get_text(entry, 0, -1) != str(archive):
        raise SystemExit("File name did not match. Stopping.")
    press(single((n for n in controls if n.get_role_name() == "button" and
                  n.get_name() in ("Otwórz", "Open")), "Open button not identified."))
    wait_for(lambda: any(matches(item, archive) for item in listed()))
    print("Clover Portals listed. Temporary installation only.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--load", action="store_true", help="Build and temporarily load this project")
    parser.add_argument("--enable-temporarily", action="store_true", help="Allow session accessibility during installation")
    parser.add_argument("--update", action="store_true", help="Replace a verified older temporary ZIP from this build directory")
    args = parser.parse_args()
    import gi
    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi, Gio, GLib
    with change_status(Gio, GLib, args.load, args.enable_temporarily):
        operate(Atspi, args.load, args.update)


if __name__ == "__main__":
    main()
