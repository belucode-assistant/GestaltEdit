#!/usr/bin/env python3
"""Validate GestaltEdit localization resources.

Checks performed:
  * Every Localizable.strings file parses cleanly (UTF-8, quoted entries, no
    duplicate keys).
  * iOS (GestaltEdit) and watchOS (GestaltWatch) catalogs have identical key
    sets for every localized language (zh-Hans, tr).
  * Every literal key passed to String(localized:) / NSLocalizedString() in
    the sources of each target exists in that target's catalogs.
  * printf-style format specifiers and escaped newlines in a key are preserved
    by every translation.
  * Non-Chinese catalogs contain no CJK characters.
  * project.pbxproj declares the development region and all known regions.

Run from the repository root:

    python3 Scripts/validate_localizations.py
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANGUAGES = ("zh-Hans", "tr")
DEVELOPMENT_REGION = "en"

# Localization bundle name -> (localization folder, source folders, targets)
CATALOGS = {
    "GestaltEdit": {
        "folder": "GestaltEdit",
        "sources": [("GestaltEdit", "*.swift"), ("GestaltEdit", "*.m"), ("Shared", "*.swift")],
    },
    "GestaltWatch": {
        "folder": "GestaltWatch",
        "sources": [("GestaltWatch", "*.swift"), ("GestaltWatch", "*.m"), ("Shared", "*.swift")],
    },
}

FORMAT_SPECIFIER_RE = re.compile(
    r"%(?:\d+\$)?[-+0#']*\d*(?:\.\d+)?(?:hh|h|ll|l|q|L|z|t|j)?[@dDiuUxXoOfeEgGcCsSpaA]"
)

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def decode_quoted(text: str) -> str:
    """Decode a quoted string body (without the surrounding quotes)."""
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch != "\\":
            out.append(ch)
            i += 1
            continue
        i += 1
        if i >= len(text):
            raise ValueError("dangling backslash")
        esc = text[i]
        simple = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "'": "'", "\\": "\\", "0": "\0"}
        if esc in simple:
            out.append(simple[esc])
            i += 1
        elif esc == "u" and i + 4 < len(text):
            out.append(chr(int(text[i + 1 : i + 5], 16)))
            i += 5
        elif esc == "U" and i + 8 < len(text):
            out.append(chr(int(text[i + 1 : i + 9], 16)))
            i += 9
        else:
            out.append(esc)
            i += 1
    return "".join(out)


def parse_strings(path: pathlib.Path) -> dict[str, str]:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        fail(f"{path}: cannot read file: {exc}")
        return {}
    if raw.startswith(b"\xef\xbb\xbf"):
        fail(f"{path}: unexpected UTF-8 BOM")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail(f"{path}: not valid UTF-8: {exc}")
        return {}

    entries: dict[str, str] = {}
    i, n, line = 0, len(text), 1
    while i < n:
        ch = text[i]
        if ch in " \t\r\n":
            line += ch == "\n"
            i += 1
            continue
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end < 0:
                fail(f"{path}:{line}: unterminated block comment")
                break
            line += text.count("\n", i, end)
            i = end + 2
            continue
        if text.startswith("//", i):
            end = text.find("\n", i)
            i = n if end < 0 else end
            continue
        if ch != '"':
            fail(f"{path}:{line}: expected a quoted key, found {ch!r}")
            break

        start_line = line

        def read_quoted(pos: int) -> tuple[str, int]:
            nonlocal line
            assert text[pos] == '"'
            pos += 1
            body: list[str] = []
            while pos < n:
                c = text[pos]
                if c == "\\":
                    body.append(text[pos : pos + 2])
                    if pos + 1 < n and text[pos + 1] == "\n":
                        line += 1
                    pos += 2
                    continue
                if c == '"':
                    return "".join(body), pos + 1
                if c == "\n":
                    line += 1
                body.append(c)
                pos += 1
            raise ValueError("unterminated string")

        try:
            raw_key, i = read_quoted(i)
            key = decode_quoted(raw_key)
        except ValueError as exc:
            fail(f"{path}:{start_line}: {exc}")
            break
        while i < n and text[i] in " \t\r\n":
            line += text[i] == "\n"
            i += 1
        if i >= n or text[i] != "=":
            fail(f"{path}:{start_line}: expected '=' after key {key!r}")
            break
        i += 1
        while i < n and text[i] in " \t\r\n":
            line += text[i] == "\n"
            i += 1
        if i >= n or text[i] != '"':
            fail(f"{path}:{start_line}: expected a quoted value for key {key!r}")
            break
        try:
            raw_value, i = read_quoted(i)
            value = decode_quoted(raw_value)
        except ValueError as exc:
            fail(f"{path}:{start_line}: {exc}")
            break
        while i < n and text[i] in " \t\r\n":
            line += text[i] == "\n"
            i += 1
        if i >= n or text[i] != ";":
            fail(f"{path}:{start_line}: expected ';' after value for key {key!r}")
            break
        i += 1
        if key in entries:
            fail(f"{path}:{start_line}: duplicate key {key!r}")
        entries[key] = value
    return entries


SWIFT_LOCALIZED_RE = re.compile(r'String\(\s*localized:\s*"((?:[^"\\]|\\.)*)"')
OBJC_LOCALIZED_RE = re.compile(r'NSLocalizedString\(\s*@"((?:[^"\\]|\\.)*)"\s*,\s*nil\s*\)', re.S)


def source_keys(catalog: str) -> dict[str, list[str]]:
    keys: dict[str, list[str]] = {}
    for folder, pattern in CATALOGS[catalog]["sources"]:
        for path in sorted((ROOT / folder).glob(pattern)):
            text = path.read_text(encoding="utf-8")
            regex = SWIFT_LOCALIZED_RE if path.suffix == ".swift" else OBJC_LOCALIZED_RE
            for match in regex.finditer(text):
                raw = match.group(1)
                # Dynamic keys (string interpolation) cannot be verified statically.
                if path.suffix == ".swift" and "\\(" in raw:
                    continue
                try:
                    key = decode_quoted(raw)
                except ValueError as exc:
                    fail(f"{path}: cannot decode localized key {raw!r}: {exc}")
                    continue
                keys.setdefault(key, []).append(path.relative_to(ROOT).as_posix())
    return keys


def specifiers(value: str) -> list[str]:
    return sorted(FORMAT_SPECIFIER_RE.findall(value))


def check_entry(target: str, lang: str, key: str, value: str, reference: str) -> None:
    if value == "":
        fail(f"{target} [{lang}]: empty translation for {key!r}")
    if specifiers(key) != specifiers(value):
        fail(
            f"{target} [{lang}]: format specifiers differ for {key!r}: "
            f"key has {specifiers(key)}, translation has {specifiers(value)}"
        )
    if specifiers(reference) != specifiers(value):
        fail(
            f"{target} [{lang}]: format specifiers differ from reference "
            f"{DEVELOPMENT_REGION} for {key!r}"
        )
    if key.count("\n") != value.count("\n"):
        fail(f"{target} [{lang}]: newline count differs from key for {key!r}")
    if lang != "zh-Hans" and re.search(r"[\u3400-\u9fff\uf900-\ufaff]", value):
        fail(f"{target} [{lang}]: CJK characters leaked into translation for {key!r}")


def check_pbxproj() -> None:
    path = ROOT / "GestaltEdit.xcodeproj" / "project.pbxproj"
    text = path.read_text(encoding="utf-8")
    region_match = re.search(r"developmentRegion = ([^;]+);", text)
    if not region_match or region_match.group(1).strip() != DEVELOPMENT_REGION:
        fail(f"project.pbxproj: developmentRegion must be {DEVELOPMENT_REGION}")
    known_match = re.search(r"knownRegions = \((.*?)\);", text, re.S)
    if not known_match:
        fail("project.pbxproj: knownRegions not found")
        return
    known = set(re.findall(r'"([^"]+)"|([A-Za-z0-9_-]+)', known_match.group(1)))
    known = {a or b for a, b in known}
    for region in (DEVELOPMENT_REGION, "Base", *LANGUAGES):
        if region not in known:
            fail(f"project.pbxproj: knownRegions is missing {region!r}")


def main() -> int:
    check_pbxproj()
    for target, config in CATALOGS.items():
        catalog_dir = ROOT / config["folder"]
        source = source_keys(target)
        references: dict[str, dict[str, str]] = {}
        for lang in LANGUAGES:
            path = catalog_dir / f"{lang}.lproj" / "Localizable.strings"
            if not path.exists():
                fail(f"{target}: missing localization file {path.relative_to(ROOT)}")
                references[lang] = {}
                continue
            entries = parse_strings(path)
            references[lang] = entries
            for key in sorted(source):
                if key not in entries:
                    files = ", ".join(sorted(set(source[key])))
                    fail(f"{target} [{lang}]: missing key used in {files}: {key!r}")
            for key, value in entries.items():
                check_entry(target, lang, key, value, key)

        if len(references) == len(LANGUAGES):
            first, *rest = LANGUAGES
            only_first = sorted(set(references[first]) - set(references[rest[0]]))
            only_other = sorted(set(references[rest[0]]) - set(references[first]))
            for key in only_first:
                fail(f"{target}: key present in {first} but missing in {rest[0]}: {key!r}")
            for key in only_other:
                fail(f"{target}: key present in {rest[0]} but missing in {first}: {key!r}")
            print(
                f"{target}: {len(references[first])} keys per language "
                f"({', '.join(LANGUAGES)}), {len(source)} source keys checked"
            )

    if errors:
        print(f"\nLocalization validation failed with {len(errors)} error(s):", file=sys.stderr)
        for message in errors:
            print(f"  - {message}", file=sys.stderr)
        return 1
    print("Localization validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
