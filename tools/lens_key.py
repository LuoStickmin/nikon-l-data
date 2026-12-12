#!/usr/bin/env python3
"""Compute / look up the L-data record key for a lens.

Key formula (2.018, v2 128-byte records):

    k1 = ((0x10 | LensSort) << 8) | (LensIDNumber ^ 0x4E)
    k2 = 0x6A00 | (MCUVersion ^ 0x65)

LensIDNumber / MCUVersion are bytes 0 and 6 of the 8-byte MakerNote LensID
(ExifTool's Nikon LensID table); LensSort is PTP property 0xD0E1.

Usage:
    python tools/lens_key.py --lensid 0x7F --mcu 0x84 --sort 1
    python tools/lens_key.py --lensid 0x7F --mcu 0x84 --sort 1 --csv out/records-2.018.csv

Without --csv only the keys are printed; with it, every matching record in the
2.018 record table is listed (k3/k4 + 27 coefficients are the lens's data slots).
"""

import argparse
import csv
import os
import sys

K1_MASK = (0x0000, 0xC0C0, 0x8080, 0x4040)
K2_MASK = (0x0000, 0x40C0, 0x8080, 0xC040)
BYTE_MASK = (0x00, 0xC0, 0x80, 0x40)


def make_key(lens_id, mcu, sort):
    k1 = ((0x10 | (sort & 0x0F)) << 8) | ((lens_id ^ 0x4E) & 0xFF)
    k2 = 0x6A00 | ((mcu ^ 0x65) & 0xFF)
    return k1, k2


def decode_records(path):
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            idx = int(r["idx"])
            ph = idx % 4
            out.append({
                "idx": idx,
                "k1": int(r["key1"]) ^ K1_MASK[ph],
                "k2": int(r["key2"]) ^ K2_MASK[ph],
                "b6": int(r["b6"]) ^ BYTE_MASK[ph],
                "k3": int(r["key3"]) ^ BYTE_MASK[ph],
                "k4": int(r["key4"]) ^ BYTE_MASK[ph],
            })
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--lensid", required=True, help="LensIDNumber, e.g. 0x7F")
    ap.add_argument("--mcu", required=True, help="MCUVersion, e.g. 0x84")
    ap.add_argument("--sort", required=True, help="PTP 0xD0E1 LensSort, e.g. 1")
    ap.add_argument("--csv", default=os.path.join(os.path.dirname(__file__), "..", "out", "records-2.018.csv"))
    a = ap.parse_args(argv)

    lens_id = int(a.lensid, 0)
    mcu = int(a.mcu, 0)
    sort = int(a.sort, 0)
    k1, k2 = make_key(lens_id, mcu, sort)
    print("LensIDNumber=0x%02X  MCUVersion=0x%02X  LensSort=%d" % (lens_id, mcu, sort))
    print("  k1 = 0x%04X   k2 = 0x%04X" % (k1, k2))

    if not os.path.exists(a.csv):
        print("(no record table at %s; keys only)" % a.csv)
        return 0

    hits = [r for r in decode_records(a.csv) if r["k1"] == k1 and r["k2"] == k2]
    print("matching records in %s: %d" % (os.path.normpath(a.csv), len(hits)))
    for r in hits:
        print("  idx=%3d k3=0x%02X k4=0x%02X b6=0x%02X" % (r["idx"], r["k3"], r["k4"], r["b6"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
