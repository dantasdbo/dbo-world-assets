#!/usr/bin/env python3
"""dbopak - tiny pack/unpack tool for DBO World .pak archives.

Format (same layout as the Taiwan 2.0 client):
  <type>.pak       index, DES-ECB encrypted, list of 140-byte entries
  <type>N.pak      data units, raw (unencrypted) file bytes

Entry (140 bytes, little endian):
  u8   unit_low
  char name[128]   e.g. ".\\texture\\gui\\icon\\i_lot_giftbox.png", zero terminated
  u8   unit_high   (unit = unit_low | unit_high << 8)
  u8   pad[2]
  u32  size
  u32  offset      (inside <type><unit>.pak)

Key: the password is folded into 8 bytes with XOR (byte i goes to i % 8, max 40 chars)
and used as a plain DES-ECB key. The index is zero padded with 1..8 bytes before encryption.

Requires: pip install pycryptodome
"""
import argparse, fnmatch, hashlib, os, struct, sys

try:
    from Crypto.Cipher import DES
except ImportError:
    sys.exit("Missing dependency: pip install pycryptodome")

DEFAULT_KEY = "NZYGLTAJF69IS2ARV6RPMC55PELLH8UYNJ39RY8"
ENTRY = struct.Struct("<B128sBxxII")  # 140 bytes
UNIT_MAX = 20 * 1024 * 1024           # same size as the original units (~20 MB)
NAME_ENC = "cp949"                     # original client names are ASCII / Korean cp949


def cipher(password, md5=False):
    if md5:  # Taiwan-style clients: the password is MD5(key) as hex text
        password = hashlib.md5(password.encode("latin-1")).hexdigest()
    folded = bytearray(8)
    for i, c in enumerate(password.encode("latin-1")[:40]):
        folded[i % 8] ^= c
    return DES.new(bytes(folded), DES.MODE_ECB)


def read_index(path, key, md5=False):
    data = open(path, "rb").read()
    data = cipher(key, md5).decrypt(data[: len(data) & ~7])
    entries = []
    for pos in range(0, len(data) - ENTRY.size + 1, ENTRY.size):
        lo, raw, hi, size, off = ENTRY.unpack_from(data, pos)
        name = raw.split(b"\0", 1)[0].decode(NAME_ENC, "replace")
        entries.append({"unit": lo | hi << 8, "name": name, "size": size, "offset": off})
    if entries and not entries[0]["name"].startswith(".\\"):
        sys.exit(f"{path}: wrong key (first entry does not look like a path)")
    return entries


def write_index(path, entries, key, md5=False):
    out = bytearray()
    for e in entries:
        raw = e["name"].encode(NAME_ENC)
        if len(raw) > 127:
            sys.exit(f"name too long (max 127 bytes): {e['name']}")
        out += ENTRY.pack(e["unit"] & 0xFF, raw, e["unit"] >> 8, e["size"], e["offset"])
    out += b"\0" * (8 - len(out) % 8)  # always 1..8 bytes, like the client
    open(path, "wb").write(cipher(key, md5).encrypt(bytes(out)))


def safe_rel(name):
    rel = name[2:] if name.startswith(".\\") else name
    parts = [p for p in rel.replace("/", "\\").split("\\") if p]
    if not parts or any(p in (".", "..") or ":" in p for p in parts):
        return None
    return os.path.join(*parts)


def cmd_list(a):
    for e in read_index(a.index, a.key, a.md5):
        if not a.filter or fnmatch.fnmatch(e["name"].lower(), a.filter.lower()):
            print(f"{e['unit']}\t{e['size']}\t{e['offset']}\t{e['name']}")


def cmd_unpack(a):
    entries = read_index(a.index, a.key, a.md5)
    base = os.path.dirname(os.path.abspath(a.index))
    prefix = os.path.splitext(os.path.basename(a.index))[0]
    handles, done, skipped = {}, 0, 0
    try:
        for e in entries:
            if a.filter and not fnmatch.fnmatch(e["name"].lower(), a.filter.lower()):
                continue
            rel = safe_rel(e["name"])
            if rel is None or e["size"] == 0:
                skipped += 1
                continue
            unit = e["unit"]
            if unit not in handles:
                handles[unit] = open(os.path.join(base, f"{prefix}{unit}.pak"), "rb")
            f = handles[unit]
            f.seek(e["offset"])
            blob = f.read(e["size"])
            dst = os.path.join(a.out, rel)
            os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
            open(dst, "wb").write(blob)
            done += 1
    finally:
        for f in handles.values():
            f.close()
    print(f"unpacked {done} files to {a.out} (skipped {skipped} empty/invalid entries)")


def cmd_pack(a):
    files = []
    for root, _, names in os.walk(a.src):
        for n in names:
            full = os.path.join(root, n)
            files.append((".\\" + os.path.relpath(full, a.src).replace("/", "\\"), full))
    files.sort(key=lambda x: x[0].lower())
    os.makedirs(a.out, exist_ok=True)
    entries, unit, unit_file, used = [], 0, None, 0
    for name, full in files:
        blob = open(full, "rb").read()
        if unit_file is None or (used and used + len(blob) > a.unit_mb * 1024 * 1024):
            if unit_file:
                unit_file.close()
                unit += 1
            unit_file, used = open(os.path.join(a.out, f"{a.type}{unit}.pak"), "wb"), 0
        unit_file.write(blob)
        entries.append({"unit": unit, "name": name, "size": len(blob), "offset": used})
        used += len(blob)
    if unit_file:
        unit_file.close()
    write_index(os.path.join(a.out, f"{a.type}.pak"), entries, a.key, a.md5)
    print(f"packed {len(entries)} files into {a.out}\\{a.type}.pak + {unit + 1 if entries else 0} unit(s)")


def main():
    p = argparse.ArgumentParser(description="DBO World .pak pack/unpack")
    p.add_argument("--key", default=DEFAULT_KEY, help="pak password (default: DBO World key)")
    p.add_argument("--md5", action="store_true", help="password is hashed with MD5 first (Taiwan-style clients)")
    s = p.add_subparsers(dest="cmd", required=True)
    l = s.add_parser("list", help="list the entries of an index (<type>.pak)")
    l.add_argument("index"); l.add_argument("--filter", help="glob, e.g. *xmas*")
    u = s.add_parser("unpack", help="extract files from an index and its units")
    u.add_argument("index"); u.add_argument("out"); u.add_argument("--filter", help="glob, e.g. *xmas*")
    k = s.add_parser("pack", help="build <type>.pak + <type>N.pak from a folder")
    k.add_argument("src", help="folder whose contents become .\\<relative path>")
    k.add_argument("type", help="pak type: tex, obj, ter, gui, flash, sound, tbl, prop, scr, lang")
    k.add_argument("out"); k.add_argument("--unit-mb", type=int, default=20)
    a = p.parse_args()
    {"list": cmd_list, "unpack": cmd_unpack, "pack": cmd_pack}[a.cmd](a)


if __name__ == "__main__":
    main()
