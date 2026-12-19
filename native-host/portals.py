#!/usr/bin/python3 -IB
"""Opt-in Firefox Native Messaging host and client for a single Linux user."""
import fcntl
import json
import os
from pathlib import Path
import select
import socket
import stat
import struct
import sys

EXTENSION = "clover-firefox-portals@users.noreply.github.com"
HOST = "pl.clover.firefox_portals"
PORTALS = ("github", "gitlab", "codeberg", "bitbucket", "router", "nextcloud",
           "proxmox", "forge", "grafana", "homeassistant", "custom",
           "chatgpt", "claude", "gemini", "huggingface", "mdn", "stackoverflow",
           "wordpress", "hosting", "nas", "crm")
STATES = ("page", "login", "verification", "navigation", "dialog", "settings")
LIMIT = 4096


def endpoint():
    base = Path(os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}")
    info = base.lstat()
    if not base.is_absolute() or not stat.S_ISDIR(info.st_mode) or \
            info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("Expected private runtime directory")
    return base / "clover-firefox-portals.sock"


def command(args):
    if args == ["status"]:
        return {"action": "status"}
    if len(args) == 2 and args[0] == "open" and args[1] in PORTALS:
        return {"action": "open", "key": args[1]}
    return None


def clean(data):
    if isinstance(data, dict) and data.get("ok") is True:
        if data.get("opened") in PORTALS:
            return {"ok": True, "opened": data["opened"]}
        if data.get("state") == "idle":
            return {"ok": True, "state": "idle"}
        if data.get("portal") in PORTALS and data.get("state") in STATES:
            return {"ok": True, "portal": data["portal"], "state": data["state"],
                    "highlighted": data.get("highlighted") is True}
    return {"ok": False}


def send(message):
    data = json.dumps(message).encode()
    sys.stdout.buffer.write(struct.pack("=I", len(data)) + data)
    sys.stdout.buffer.flush()


def exchange(request, seq):
    send(dict(request, id=seq))
    if not select.select([sys.stdin], [], [], 6)[0]:
        raise EOFError
    stream = sys.stdin.buffer
    header = stream.read(4)
    if len(header) != 4:
        raise EOFError
    size, = struct.unpack("=I", header)
    if not 0 < size <= LIMIT:
        raise EOFError
    msg = json.loads(stream.read(size))
    if not isinstance(msg, dict) or msg.get("id") != seq:
        raise EOFError
    return clean(msg.get("result"))


def serve():
    path = endpoint()
    os.umask(0o077)
    with path.with_suffix(".lock").open("a") as lock, socket.socket(socket.AF_UNIX) as server:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if path.exists():
            if not stat.S_ISSOCK(path.lstat().st_mode):
                raise ValueError("Socket path occupied")
            path.unlink()
        server.bind(str(path))
        try:
            path.chmod(0o600)
            server.listen(4)
            send({"ready": True})
            seq = 0
            while True:
                ready = select.select([server, sys.stdin], [], [])[0]
                if sys.stdin in ready:  # Parent closed or sent an unsolicited message.
                    return 0
                conn, _ = server.accept()
                with conn:
                    conn.settimeout(2)
                    _, uid, _ = struct.unpack("3i", conn.getsockopt(socket.SOL_SOCKET,
                                                                   socket.SO_PEERCRED, 12))
                    if uid != os.getuid():
                        continue
                    try:
                        with conn.makefile("rb") as stream:
                            line = stream.readline(64)
                        req = command(line.decode("ascii").split()) if line.endswith(b"\n") else None
                    except (TimeoutError, ConnectionError, UnicodeError):
                        continue
                    seq += 1
                    reply = exchange(req, seq) if req else {"ok": False}
                    try:
                        conn.sendall(json.dumps(reply).encode() + b"\n")
                    except (TimeoutError, ConnectionError):
                        pass
        except EOFError:
            return 0
        finally:
            path.unlink(missing_ok=True)


def client(args):
    if not command(args):
        print("Usage: clover-portals status | open {" + ",".join(PORTALS) + "}", file=sys.stderr)
        return 2
    with socket.socket(socket.AF_UNIX) as conn:
        conn.settimeout(9)
        conn.connect(str(endpoint()))
        conn.sendall((" ".join(args) + "\n").encode())
        with conn.makefile("rb") as stream:
            result = clean(json.loads(stream.readline(LIMIT)))
    print(json.dumps(result))
    return 0 if result["ok"] else 1


def main(args):
    try:
        if len(args) == 2 and args[1] == EXTENSION and Path(args[0]).name == HOST + ".json":
            return serve()
        return client(args)
    except (ValueError, OSError):
        print("Bridge unavailable. Check Firefox, local host and the Linux and Codex switch.",
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
