#!/usr/bin/env python3
"""Validate every mod in the Zapret-Mods repository for zapret2 (winws2.exe) conformance.

Stdlib only, works on ubuntu-latest python3 and on Windows.

The reference for function names, modifiers and blob symbols is the zapret2 runtime
(branch runtime/zapret2 of zapret-discord-youtube, release v2.0.0):
  lua/zapret-antidpi.lua  -> registered --lua-desync functions and their parameters
  lua/blobs.lua           -> the only valid blob symbols

Usage:
    python scripts/validate_mods.py [--root PATH] [--runtime PATH] [--verbose]

Exit code 0 = everything valid, 1 = at least one violation (report on stdout).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# --------------------------------------------------------------------------- rules

SCHEMA = "zapret-zen-mod-v2"
CORE = "zapret2"
MIN_APP_VERSION_DEFAULT = "2.0.0"

REQUIRED_MANIFEST_FIELDS = ("schema", "id", "name", "description", "author", "version")
SETTINGS_ENUMS = {
    "ipset_mode": {"loaded", "none", "any"},
    "game_mode": {"disabled", "tcp", "udp", "tcpudp"},
    "youtube_ws_mode": {"disabled", "ws-fake", "ws-disorder", "ws-disorder2"},
}
SETTINGS_KEYS = set(SETTINGS_ENUMS)
HUB_REQUIRED_FIELDS = ("name", "slug", "version")

# Variables a strategy .bat may legitimately leave unresolved for winws2:
# the service.bat preamble expands the first group before start, ICMD expands the second.
SANCTIONED_VARS = {
    "%~dp0", "%~n0",
    "%GameFilter%", "%GameFilterTCP%", "%GameFilterUDP%",
    "%YoutubeWSOptions%", "%YoutubeWSProfile%",
    "%BIN%", "%LISTS%", "%LUA%",
}
AUTO_VARS = {"%GameFilter%", "%GameFilterTCP%", "%GameFilterUDP%"}

LUA_INIT_BLOCK = (
    "--lua-init=@\"%LUA%blobs.lua\"",
    "--lua-init=@\"%LUA%zapret-lib.lua\"",
    "--lua-init=@\"%LUA%zapret-antidpi.lua\"",
)
PREAMBLE_CALLS = (
    "call service.bat status_zapret",
    "call service.bat check_updates",
    "call service.bat load_game_filter",
    "call service.bat load_youtube_ws",
    "call service.bat load_user_lists",
)
WINWS_EXE_RE = re.compile(r"(?<![\w.-])winws\.exe(?![.\w])", re.IGNORECASE)
V1_FLAG_RE = re.compile(r"--dpi-desync[\w-]*")
VAR_RE = re.compile(r"%~?[A-Za-z0-9_]+%")
LOGICAL_CONTINUATION = "^"

# lua-desync arguments that are NOT plain parameter names (flags and sub-tokens)
FLAG_ARGUMENTS = set()

PAYLOAD_TYPES = {
    "tls_client_hello", "tls_server_hello", "dtls_client_hello", "dtls_server_hello",
    "quic_initial", "http_req", "http_reply", "dht", "discord_ip_discovery", "stun",
    "xmpp_stream", "xmpp_starttls", "xmpp_proceed", "xmpp_features", "dns_query",
    "dns_response", "mtproto_initial", "bt_handshake", "utp_bt_handshake", "http", "tls",
    "dtls", "quic", "wireguard", "discord", "xmpp", "dns", "mtproto", "bt", "utp_bt",
    "unknown", "all", "empty",
}
L7_TYPES = PAYLOAD_TYPES - {"unknown", "all", "empty"} | {"discord", "stun", "quic", "dht"}
IPSET_MODES = {"loaded", "none", "any"}


# --------------------------------------------------------------------------- helpers

def logical_lines(text: str) -> list[str]:
    """Join caret-continued lines exactly like cmd.exe does for a .bat file."""
    lines: list[str] = []
    current: list[str] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line or line.lstrip().startswith("::") or line.lstrip().lower().startswith("rem "):
            continue
        if line.endswith(LOGICAL_CONTINUATION):
            current.append(line[:-1])
            continue
        current.append(line)
        lines.append("".join(current).strip())
        current = []
    if current:
        lines.append("".join(current).strip())
    return [line for line in lines if line]


def batch_tokens(line: str) -> list[str]:
    """Split a cmd line the way winws2 will see it (quotes group, they are removed)."""
    tokens: list[str] = []
    current: list[str] = []
    in_quotes = False
    for char in line:
        if char == '"':
            in_quotes = not in_quotes
            continue
        if not in_quotes and char in " \t":
            if current:
                tokens.append("".join(current))
                current = []
            continue
        current.append(char)
    if current:
        tokens.append("".join(current))
    return tokens


def strip_value(token: str) -> str:
    return token.split("=", 1)[0]


def load_antidpi_spec(path: Path) -> tuple[dict[str, set[str]], set[str]]:
    """Return ({function: {allowed args}}, standard_args) parsed from zapret-antidpi.lua."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    standard: set[str] = set()
    for match in re.finditer(r"^\s*\*\s+([a-z0-9_]+)(?:\[=|=\S+)?\s+-(?!-)", text, re.MULTILINE):
        standard.add(match.group(1))
    standard.update({"repeats", "ip_id", "ip_id_conn", "payload", "dir", "blob", "tcp_seq",
                     "tcp_ack", "tcp_ts", "tcp_md5", "tcp_ts_up", "tcp_nop_del", "ip_ttl",
                     "ip6_ttl", "ip_autottl", "ip6_autottl", "fool", "badsum",
                     "tcp_flags_set", "tcp_flags_unset", "ipfrag", "ipfrag_disorder",
                     "ipfrag_pos", "ipfrag_next", "rawsend", "ifout", "fwmark"})
    functions: dict[str, set[str]] = {}
    for match in re.finditer(
        r"^(?!--)function\s+([a-z0-9_]+)\s*\(ctx,\s*desync\)(.*?)^end\s*$",
        text,
        re.MULTILINE | re.DOTALL,
    ):
        name, body = match.group(1), match.group(2)
        args = set()
        for arg in re.finditer(r"desync\.arg\.([a-z0-9_]+)", body):
            args.add(arg.group(1))
        if "desync_opts(desync)" in body or "rawsend_dissect" in body:
            args |= standard
        args |= {a for a in re.findall(r"desync\.arg\.([a-z0-9_]+)", body)}
        # flags used as plain truthiness without desync.arg (e.g. `optional`) live in standard
        functions[name] = args | standard | {"optional"}
    return functions, standard


def load_blob_names(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    block = text.split("local blobs = {", 1)[1].split("}", 1)[0]
    return set(re.findall(r"^\s*([A-Za-z0-9_]+)\s*=", block, re.MULTILINE))


# Simulated load_* results used when only a mod folder is available (CI runs without
# the runtime checkout). Must mirror `:load_user_lists` in service.bat.
SIMULATED_BASE = {
    "lists": {
        "ipset-exclude-user.txt", "list-general-user.txt", "list-exclude-user.txt",
        "ipset-exclude.txt", "list-exclude.txt", "list-general.txt", "list-google.txt",
    },
}

# --------------------------------------------------------------------------- checks

class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where: str, message: str) -> None:
        self.errors.append(f"{where}: {message}")

    def warn(self, where: str, message: str) -> None:
        self.warnings.append(f"{where}: {message}")


def parse_port_list(value: str, where: str, report: Report) -> list[str]:
    items = value.split(",")
    for item in items:
        if item in AUTO_VARS:
            continue
        if not re.fullmatch(r"\d{1,5}(?:-\d{1,5})?", item):
            report.error(where, f"invalid port list item {item!r} in {value!r}")
    return items


def check_bat(path: Path, rel: str, spec, blobs: set[str], base_lists: set[str],
              report: Report) -> None:
    functions, _standard = spec
    text = path.read_text(encoding="utf-8-sig", errors="replace")

    if WINWS_EXE_RE.search(text.replace("winws2.exe", "")):
        report.error(rel, "references winws.exe (v1 runtime)")
    for flag in V1_FLAG_RE.findall(text):
        report.error(rel, f"v1 flag {flag} is not valid in zapret2")
    if "winws2.exe" not in text:
        report.error(rel, "does not launch winws2.exe")
    if "%BIN_PATH%" in text:
        report.error(rel, "uses undefined variable %BIN_PATH%")

    lines = logical_lines(text)
    if not lines or lines[0] != "@echo off":
        report.error(rel, "first line must be '@echo off'")
    if len(lines) < 2 or lines[1] != "chcp 65001 > nul":
        report.error(rel, "second line must be 'chcp 65001 > nul'")
    physical = text.splitlines()
    try:
        bin_line = next(i for i, line in enumerate(physical)
                        if line.strip().lower().startswith('set "bin='))
    except StopIteration:
        bin_line = len(physical)
        report.error(rel, 'missing `set "BIN=%~dp0bin\\"` environment setup')
    preamble = [line.strip().lower() for line in physical[:bin_line]]
    if 'cd /d "%~dp0"' not in preamble:
        report.error(rel, 'missing `cd /d "%~dp0"` before the environment setup')
    for call in PREAMBLE_CALLS:
        if call not in text:
            report.error(rel, f"missing preamble call: {call}")
    for var in ('set "BIN=%~dp0bin\\"', 'set "LISTS=%~dp0lists\\"', 'set "LUA=%~dp0lua\\"',
                "cd /d %BIN%"):
        if var not in text:
            report.error(rel, f"missing environment setup line: {var}")

    start_index = None
    for index, line in enumerate(lines):
        if line.startswith("start ") and "winws2.exe" in line:
            start_index = index
            break
    if start_index is None:
        report.error(rel, "no 'start ... winws2.exe' launch line")
        return

    start_line = lines[start_index]
    if not re.search(r'--wf-tcp-out=\S+', start_line):
        report.error(rel, "launch line has no --wf-tcp-out filter")
    if not re.search(r'--wf-udp-out=\S+', start_line):
        report.error(rel, "launch line has no --wf-udp-out filter")
    if "%YoutubeWSOptions%" not in start_line:
        report.error(rel, "launch line does not pass %YoutubeWSOptions%")

    strategy = lines[start_index:]
    body = " ".join(strategy)
    if "%YoutubeWSProfile%" not in body:
        report.error(rel, "no %YoutubeWSProfile% placeholder before the strategy profiles")
    for init in LUA_INIT_BLOCK:
        if init not in body:
            report.error(rel, f"missing lua init: {init}")

    tokens = [tok for line_tokens in (batch_tokens(line) for line in strategy)
              for tok in line_tokens]

    unresolved = set()
    for token in tokens:
        for var in VAR_RE.findall(token):
            if var not in SANCTIONED_VARS:
                unresolved.add(var)
    for var in sorted(unresolved):
        report.error(rel, f"unresolved variable {var}")

    profiles = 0
    inline_blobs: set[str] = set()
    for token in tokens:
        if token == "--new":
            profiles += 1
        elif token.startswith("--name="):
            profiles += 1
        elif token.startswith("--lua-desync="):
            check_lua_desync(rel, token[len("--lua-desync="):], functions,
                             blobs | inline_blobs, report)
        elif token.startswith("--payload="):
            for payload in token.split("=", 1)[1].split(","):
                if payload not in PAYLOAD_TYPES:
                    report.error(rel, f"unknown payload type {payload!r}")
        elif token.startswith("--filter-l7="):
            for l7 in token.split("=", 1)[1].split(","):
                if l7 not in L7_TYPES:
                    report.error(rel, f"unknown L7 filter {l7!r}")
        elif token.startswith("--filter-tcp=") or token.startswith("--filter-udp="):
            parse_port_list(token.split("=", 1)[1], rel, report)
        elif token.startswith("--wf-tcp-out=") or token.startswith("--wf-udp-out="):
            parse_port_list(token.split("=", 1)[1], rel, report)
        elif token.startswith("--ipset=") or token.startswith("--hostlist="):
            raw_value = token.split("=", 1)[1]
            name = re.sub(r"^%(?:LISTS|BIN)%|^%~dp0(?:lists|bin)[\\/]", "", raw_value)
            name = name.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
            if name not in base_lists and not (path.parent / "lists" / name).is_file():
                report.error(rel, f"referenced list {name!r} does not exist in the mod "
                                  f"and is not provided by the base runtime")
        elif token.startswith("--blob="):
            # global inline blob definition: --blob=name:0xHEX
            definition = re.fullmatch(r"--blob=([A-Za-z0-9_]+):(0x[0-9A-Fa-f]+)",
                                      token)
            if not definition:
                report.error(rel, f"malformed --blob definition {token!r}")
            else:
                inline_blobs.add(definition.group(1))

    if "--new" not in tokens:
        report.error(rel, "strategy contains no --new profile separator")


def check_lua_desync(rel: str, expr: str, functions: dict[str, set[str]],
                     blobs: set[str], report: Report) -> None:
    parts = expr.split(":")
    name = parts[0]
    if not name:
        report.error(rel, "empty --lua-desync")
        return
    if name not in functions:
        report.error(rel, f"unknown --lua-desync function {name!r} "
                          f"(not registered in zapret-antidpi.lua)")
        return
    allowed = functions[name]
    for arg in parts[1:]:
        if not arg:
            report.error(rel, f"--lua-desync={name}: empty argument")
            continue
        key, _, value = arg.partition("=")
        if key not in allowed:
            report.error(rel, f"--lua-desync={name}: unsupported argument {key!r}")
        if key == "blob" and value and value not in blobs:
            report.error(rel, f"--lua-desync={name}: unknown blob {value!r} "
                              f"(only symbols from blobs.lua are valid)")
        if key == "seqovl_pattern" and value and value not in blobs:
            report.error(rel, f"--lua-desync={name}: unknown seqovl_pattern {value!r}")
        if key == "pos" and not re.fullmatch(
            r"[-+]?\d+([.,][a-z0-9+_-]+)*", value, re.IGNORECASE
        ):
            report.error(rel, f"--lua-desync={name}: malformed pos={value!r}")


def check_manifest(folder: Path, rel: str, report: Report) -> dict:
    path = folder / "mod.json"
    if not path.is_file():
        report.error(rel, "mod.json is missing")
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        report.error(rel, f"mod.json is not valid JSON: {exc}")
        return {}
    for field in REQUIRED_MANIFEST_FIELDS:
        if not str(data.get(field, "")).strip():
            report.error(rel, f"mod.json: missing required field {field!r}")
    if data.get("schema") != SCHEMA:
        report.error(rel, f"mod.json: schema must be {SCHEMA!r}, got {data.get('schema')!r}")
    if data.get("core") != CORE:
        report.error(rel, f"mod.json: core must be {CORE!r}, got {data.get('core')!r}")
    if not str(data.get("min_app_version", "")).strip():
        report.error(rel, "mod.json: min_app_version is required")
    settings = data.get("settings", {})
    if not isinstance(settings, dict):
        report.error(rel, "mod.json: settings must be an object")
        settings = {}
    for key, value in settings.items():
        if key not in SETTINGS_KEYS:
            report.error(rel, f"mod.json: unknown settings key {key!r}")
        elif key in SETTINGS_ENUMS and str(value).lower() not in SETTINGS_ENUMS[key]:
            report.error(rel, f"mod.json: settings.{key}={value!r} is not one of "
                              f"{sorted(SETTINGS_ENUMS[key])}")
    hub = folder / "zapret-hub-mod.json"
    if hub.is_file():
        try:
            hub_data = json.loads(hub.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            report.error(rel, f"zapret-hub-mod.json is not valid JSON: {exc}")
        else:
            for field in HUB_REQUIRED_FIELDS:
                if not str(hub_data.get(field, "")).strip():
                    report.error(rel, f"zapret-hub-mod.json: missing {field!r}")
    return data


# --------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Zapret-Mods for zapret2")
    parser.add_argument("--root", default=None, help="repository root (default: script parents)")
    parser.add_argument("--runtime", default=None,
                        help="zapret2 runtime folder holding lua/blobs.lua and lua/zapret-antidpi.lua")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve() if args.root else Path(__file__).resolve().parents[1]
    report = Report()

    if args.runtime:
        runtime = Path(args.runtime).resolve()
        spec = load_antidpi_spec(runtime / "lua" / "zapret-antidpi.lua")
        blobs = load_blob_names(runtime / "lua" / "blobs.lua")
        base_lists = set(SIMULATED_BASE["lists"])
        lists_dir = runtime / "lists"
        if lists_dir.is_dir():
            base_lists |= {p.name for p in lists_dir.iterdir()
                           if p.is_file() and not p.name.endswith(".backup")}
    else:
        raise SystemExit("--runtime is required: point it at a zapret2 runtime "
                         "(lua/zapret-antidpi.lua, lua/blobs.lua)")

    folders = sorted(
        p for p in root.iterdir()
        if p.is_dir() and not p.name.startswith(".") and (p / "mod.json").is_file()
    )
    if not folders:
        report.error(str(root), "no mod folders with mod.json found")

    total_bats = 0
    for folder in folders:
        rel = folder.name
        check_manifest(folder, rel, report)
        bats = sorted(folder.glob("*.bat"))
        if not bats:
            report.warn(rel, "mod folder has no .bat strategy files")
        for bat in bats:
            total_bats += 1
            check_bat(bat, f"{rel}/{bat.name}", spec, blobs, base_lists, report)

    for warning in report.warnings:
        print(f"warning: {warning}")
    for error in report.errors:
        print(f"error: {error}")

    print()
    print(f"mods: {len(folders)}  strategies: {total_bats}  "
          f"lua functions: {len(spec[0])}  blobs: {len(blobs)}")
    if report.errors:
        print(f"FAILED: {len(report.errors)} violation(s), {len(report.warnings)} warning(s)")
        return 1
    print(f"OK: all checks passed, {len(report.warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
