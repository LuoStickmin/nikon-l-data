#!/usr/bin/env python3
"""Build Nikon L-data (distortion control data) files that include third-party lenses.

The camera selects a lens entry by four keys inside the container:

    k1 = (0x10 | LensSort) << 8 | (LensIDNumber ^ 0x4E)
    k2 = 0x6A00 | (MCUVersion ^ 0x65)
    k3 / k4 = focal-length slot (k3 in F8/F4/F0/EA/E0, k4 in 90/91)

Nikon ships records for its own lenses only, so a third-party lens never matches.
This tool appends entries for arbitrary lenses, reusing the coefficient body of a
"Nikon lens that is optically close" (the donor).

Record bodies are phase-dependent: the 27 coefficient words are masked by
`index % 4`, so an appended record must live at an index whose phase equals its
donor's phase.  The tool takes care of that by inserting filler records whose keys
can never match (k1 = k2 = 0).

Usage
-----
    python tools/nkld_lens_db.py donors --index out/lens-index-2.018.csv --focal 17-50
    python tools/nkld_lens_db.py build --base NKLD0218.BIN --lenses lenses.json --out NKLD0225.BIN
    python tools/nkld_lens_db.py inspect NKLD0225.BIN

`--base` is the official file from Nikon (NKLD0218.BIN, not redistributed here).
`--version` defaults to the base version plus one (the camera refuses to install an
equal or lower version).
"""

import argparse
import csv
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nkld

K1_MASK = (0x0000, 0xC0C0, 0x8080, 0x4040)
K2_MASK = (0x0000, 0x40C0, 0x8080, 0xC040)
BYTE_MASK = (0x00, 0xC0, 0x80, 0x40)
TAG_MASK = (0x0000, 0xC040, 0x8080, 0x40C0)
TAG_PLAIN = 0x3433

K3_VALUES = (0xF8, 0xF4, 0xF0, 0xEA, 0xE0)
K4_VALUES = (0x90, 0x91)

SLOT_SETS = {
    "all": [(k3, k4) for k3 in K3_VALUES for k4 in K4_VALUES],
    "six": [(0xF8, 0x90), (0xF4, 0x90), (0xF4, 0x91), (0xEA, 0x90), (0xE0, 0x90), (0xE0, 0x91)],
    "one": [(0xF8, 0x90)],
}

MAX_CONTAINER = 0x20000   # the loader checks the length field against 0x20000


def num(x):
    return int(x, 0) if isinstance(x, str) else int(x)


def key_from_lens(lensid, mcu, sort):
    lensid, mcu, sort = num(lensid), num(mcu), num(sort)
    return ((0x10 | (sort & 0x0F)) << 8) | ((lensid ^ 0x4E) & 0xFF), 0x6A00 | ((mcu ^ 0x65) & 0xFF)


def build_record(donor_rec, phase, k1, k2, b6, k3, k4):
    rec = bytearray(donor_rec)
    struct.pack_into(">H", rec, 0, TAG_PLAIN ^ TAG_MASK[phase])
    struct.pack_into(">H", rec, 2, (k1 ^ K1_MASK[phase]) & 0xFFFF)
    struct.pack_into(">H", rec, 4, (k2 ^ K2_MASK[phase]) & 0xFFFF)
    rec[6] = (b6 ^ BYTE_MASK[phase]) & 0xFF
    rec[7] = (k3 ^ BYTE_MASK[phase]) & 0xFF
    rec[8] = (k4 ^ BYTE_MASK[phase]) & 0xFF
    return bytes(rec)


def plain_fields(rec, phase):
    k1 = struct.unpack_from(">H", rec, 2)[0] ^ K1_MASK[phase]
    k2 = struct.unpack_from(">H", rec, 4)[0] ^ K2_MASK[phase]
    return k1, k2, rec[6] ^ BYTE_MASK[phase], rec[7] ^ BYTE_MASK[phase], rec[8] ^ BYTE_MASK[phase]


def build(base_path, lens_list, out_path, version=None):
    raw = bytearray(open(base_path, "rb").read())
    d = nkld.parse(bytes(raw))
    off, count = d["offset"], d["count"]
    base_version = d["version"]

    if version is None:
        version = base_version + 1
    version = int(version)

    # filler bodies: one existing record per phase
    filler = {}
    for i in range(count):
        filler.setdefault(i % 4, d["records"][i])

    plan = []          # (phase, record bytes)
    used_keys = set()
    for lens in lens_list:
        k1, k2 = key_from_lens(lens["lensid"], lens["mcu"], lens.get("sort", 1))
        donor_idx = int(lens["donor"])
        if not 0 <= donor_idx < count:
            raise SystemExit("donor %d out of range for %s" % (donor_idx, lens.get("name")))
        donor = d["records"][donor_idx]
        ph = donor_idx % 4
        b6 = donor[6] ^ BYTE_MASK[ph]
        slots = SLOT_SETS[lens.get("slots", "all")]
        for k3, k4 in slots:
            if (k1, k2, k3, k4) in used_keys:
                continue
            used_keys.add((k1, k2, k3, k4))
            plan.append((ph, build_record(donor, ph, k1, k2, b6, k3, k4), lens.get("name", "?"), k1, k2, k3, k4))

    appended = []
    idx = count
    for ph, rec, name, k1, k2, k3, k4 in plan:
        while idx % 4 != ph:
            fph = idx % 4
            frec = bytearray(filler[fph])
            struct.pack_into(">H", frec, 2, 0x0000 ^ K1_MASK[fph])
            struct.pack_into(">H", frec, 4, 0x0000 ^ K2_MASK[fph])
            appended.append(bytes(frec))
            idx += 1
        appended.append(rec)
        idx += 1

    buf = bytearray(raw[:off + count * nkld.REC]) + b"".join(appended) + bytearray(raw[off + count * nkld.REC:])
    n = len(appended)
    struct.pack_into(">H", buf, 4, version)
    struct.pack_into(">H", buf, 6, count + n)
    struct.pack_into(">I", buf, 0x0C, d["size_a"] + n * nkld.REC)
    struct.pack_into(">H", buf, 0x1E, d["size_b"] + n * nkld.REC)

    d2 = nkld.parse(bytes(buf))
    struct.pack_into(">H", buf, d2["end"], nkld.crc16(bytes(buf[:d2["end"]])))
    crc_at = d2["end"] + d2["len1"]
    struct.pack_into(">H", buf, crc_at, nkld.crc16(bytes(buf[:crc_at])))

    d3 = nkld.parse(bytes(buf))
    assert d3["crc_data_stored"] == d3["crc_data_actual"], "data CRC mismatch"
    assert d3["crc_final_stored"] == d3["crc_final_actual"], "file CRC mismatch"

    # read back every planned record
    pos = count
    for ph, rec, name, k1, k2, k3, k4 in plan:
        while pos % 4 != ph:
            pos += 1
        got = d3["records"][pos]
        gk1, gk2, gb6, gk3, gk4 = plain_fields(got, pos % 4)
        if (gk1, gk2, gk3, gk4) != (k1, k2, k3, k4):
            raise SystemExit("readback mismatch at idx %d for %s" % (pos, name))
        pos += 1

    size = len(buf)
    version_str = "%d.%03d" % (version >> 8, version & 0xFF)
    print("base   : %s  version %s  records %d" % (os.path.basename(base_path), d["version_str"], count))
    print("output : %s  version %s  records %d  bytes %d" % (out_path, version_str, d3["count"], size))
    print("appended %d records (%d real + %d filler) for %d lens(es)"
          % (n, len(plan), n - len(plan), len(lens_list)))
    if size > MAX_CONTAINER:
        print("WARNING: file is larger than 0x%X bytes; the loader may reject it" % MAX_CONTAINER)
    elif size > MAX_CONTAINER * 0.9:
        print("note: %d bytes left before the 0x%X container limit" % (MAX_CONTAINER - size, MAX_CONTAINER))
    for lens in lens_list:
        k1, k2 = key_from_lens(lens["lensid"], lens["mcu"], lens.get("sort", 1))
        print("  %-46s k1=0x%04X k2=0x%04X donor=%s slots=%s"
              % (lens.get("name", "?"), k1, k2, lens["donor"], lens.get("slots", "all")))
    open(out_path, "wb").write(buf)
    print("wrote", out_path)
    return 0


def inspect(path):
    d = nkld.parse(open(path, "rb").read())
    print("version %s  records %d  bytes %d" % (d["version_str"], d["count"], os.path.getsize(path)))
    print("data CRC %04X %s  file CRC %04X %s"
          % (d["crc_data_stored"], "OK" if d["crc_data_stored"] == d["crc_data_actual"] else "BAD",
             d["crc_final_stored"], "OK" if d["crc_final_stored"] == d["crc_final_actual"] else "BAD"))
    seen = {}
    for i, rec in enumerate(d["records"]):
        k1, k2, b6, k3, k4 = plain_fields(rec, i % 4)
        seen.setdefault((k1, k2), set()).add((k3, k4))
    multi = [(k, v) for k, v in seen.items() if len(v) > 1]
    print("distinct lens keys: %d, keys with multiple slots: %d" % (len(seen), len(multi)))
    return 0


def donors(csv_path, focal=None, aperture=None):
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    out = []
    for r in rows:
        name = r.get("lens", "")
        if not name:
            continue
        if focal and focal not in name:
            continue
        if aperture and aperture not in name:
            continue
        out.append(r)
    for r in out:
        print("%4s  phase %s  %-34s  %s" % (r["idx"], r["phase"], r["lens"][:34], name_slots(r)))
    print("(%d candidates)" % len(out))
    return 0


def name_slots(r):
    return "k1=%s k2=%s k3=%s k4=%s" % (r["k1"], r["k2"], r["k3"], r["k4"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build", help="append lens entries and write a new container")
    p.add_argument("--base", required=True, help="official NKLD0218.BIN")
    p.add_argument("--lenses", required=True, help="JSON file describing the lenses")
    p.add_argument("--out", required=True)
    p.add_argument("--version", type=lambda s: int(s, 0), default=None,
                   help="container version, e.g. 0x0219 or 0x0213; default base+1")

    p = sub.add_parser("inspect", help="print container summary")
    p.add_argument("file")

    p = sub.add_parser("donors", help="list donor candidates from out/lens-index-2.018.csv")
    p.add_argument("--index", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                   "..", "out", "lens-index-2.018.csv"))
    p.add_argument("--focal", help="substring of the lens name, e.g. 17-50")
    p.add_argument("--aperture", help="substring, e.g. f/2.8")

    args = ap.parse_args(argv)
    if args.cmd == "build":
        data = json.load(open(args.lenses, encoding="utf-8"))
        return build(args.base, data["lenses"], args.out, args.version)
    if args.cmd == "inspect":
        return inspect(args.file)
    if args.cmd == "donors":
        return donors(args.index, args.focal, args.aperture)
    return 1


if __name__ == "__main__":
    sys.exit(main())

