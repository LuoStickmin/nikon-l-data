#!/usr/bin/env python3
"""Insert lens records into an NKLD container (prototype builder for third-party lenses).

The 2.018 record table has no free space, but the trailer is reachable by offset,
so a lens can be added by appending its records at the end of the record array and
fixing the three length fields plus both CRC16s.

Record header layout (128 B, big-endian, 4-phase XOR masks restored here):

    +0 tag(2) +2 k1 +4 k2 +6 b6 +7 k3 +8 k4 +9 pad
    +0xA wordA(4) +0xE wordB(4) +0x12 halfC(2) +0x14 27 x u32

Only the key bytes (tag/k1/k2/b6/k3/k4) are rebuilt; wordA/wordB/halfC and the 27
coefficient words are copied from a donor record of the same lens family, because
their semantics (and the coefficient obfuscation) are still unresolved.  The tool
therefore produces a *structurally valid* container: it proves the key arithmetic
and the CRC/relocation path, not the optical correction.

Usage:
    python tools/nkld_add_lens.py NKLD0218.BIN out.bin --lensid 0xF3 --mcu 0x84 --sort 1 --donor 129
    python tools/nkld_add_lens.py NKLD0218.BIN out.bin --k1 0x11BD --k2 0x6AE1 --donor 129 --count 6
"""

import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nkld

K1_MASK = (0x0000, 0xC0C0, 0x8080, 0x4040)
K2_MASK = (0x0000, 0x40C0, 0x8080, 0xC040)
BYTE_MASK = (0x00, 0xC0, 0x80, 0x40)
TAG_MASK = (0x0000, 0xC040, 0x8080, 0x40C0)  # 0x3433 -> 3433/F473/B4B3/74F3
TAG_PLAIN = 0x3433

# (k3, k4) slots of a full 6-record lens entry, from the 2.018 table
SIX = [(0xF8, 0x90), (0xF4, 0x90), (0xF4, 0x91), (0xEA, 0x90), (0xE0, 0x90), (0xE0, 0x91)]
FOUR = [(0xF8, 0x90), (0xF4, 0x90), (0xEA, 0x90), (0xE0, 0x90)]


def build_record(phase, k1, k2, b6, k3, k4, donor):
    rec = bytearray(donor)
    struct.pack_into(">H", rec, 0, TAG_PLAIN ^ TAG_MASK[phase])
    struct.pack_into(">H", rec, 2, (k1 ^ K1_MASK[phase]) & 0xFFFF)
    struct.pack_into(">H", rec, 4, (k2 ^ K2_MASK[phase]) & 0xFFFF)
    rec[6] = (b6 ^ BYTE_MASK[phase]) & 0xFF
    rec[7] = (k3 ^ BYTE_MASK[phase]) & 0xFF
    rec[8] = (k4 ^ BYTE_MASK[phase]) & 0xFF
    return bytes(rec)


def add(raw, key1, key2, donor_idx, slots):
    d = nkld.parse(raw)
    if not 0 <= donor_idx < d["count"]:
        sys.exit("donor record %d out of range" % donor_idx)
    donor = d["records"][donor_idx]
    end = d["end"]
    count = d["count"]

    new = []
    for i, (k3, k4) in enumerate(slots):
        phase = (count + i) % 4
        new.append(build_record(phase, key1, key2, donor[6] ^ BYTE_MASK[donor_idx % 4], k3, k4, donor))

    buf = bytearray(raw[:end]) + b"".join(new) + bytearray(raw[end:])
    struct.pack_into(">H", buf, 6, count + len(new))
    struct.pack_into(">I", buf, 0x0C, d["size_a"] + len(new) * nkld.REC)
    struct.pack_into(">H", buf, 0x1E, d["size_b"] + len(new) * nkld.REC)
    return bytes(buf), new


def fix_crcs(raw):
    buf = bytearray(raw)
    d = nkld.parse(raw)
    end = d["end"]
    struct.pack_into(">H", buf, end, nkld.crc16(bytes(buf[:end])))
    crc_at = end + d["len1"]
    struct.pack_into(">H", buf, crc_at, nkld.crc16(bytes(buf[:crc_at])))
    return bytes(buf)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file")
    ap.add_argument("out")
    ap.add_argument("--lensid", help="LensIDNumber, e.g. 0xF3")
    ap.add_argument("--mcu", help="MCUVersion, e.g. 0x84")
    ap.add_argument("--sort", help="PTP 0xD0E1 LensSort, e.g. 1")
    ap.add_argument("--k1", help="explicit k1 (overrides --lensid/--sort)")
    ap.add_argument("--k2", help="explicit k2 (overrides --mcu)")
    ap.add_argument("--donor", type=int, required=True, help="record index to clone the body from")
    ap.add_argument("--count", type=int, choices=(4, 6), default=6, help="4 or 6 records (default 6)")
    a = ap.parse_args(argv)

    if a.k1:
        k1 = int(a.k1, 0)
    else:
        if not (a.lensid and a.sort):
            sys.exit("need --k1, or --lensid with --sort")
        k1 = ((0x10 | (int(a.sort, 0) & 0x0F)) << 8) | ((int(a.lensid, 0) ^ 0x4E) & 0xFF)
    if a.k2:
        k2 = int(a.k2, 0)
    else:
        if not a.mcu:
            sys.exit("need --k2 or --mcu")
        k2 = 0x6A00 | ((int(a.mcu, 0) ^ 0x65) & 0xFF)

    raw = open(a.file, "rb").read()
    d0 = nkld.parse(raw)
    slots = SIX if a.count == 6 else FOUR
    new_raw, new = add(raw, k1, k2, a.donor, slots)
    new_raw = fix_crcs(new_raw)
    d1 = nkld.parse(new_raw)

    print("donor   : record %d (k1=0x%04X k2=0x%04X)" % (
        a.donor,
        struct.unpack_from(">H", d0["records"][a.donor], 2)[0] ^ K1_MASK[a.donor % 4],
        struct.unpack_from(">H", d0["records"][a.donor], 4)[0] ^ K2_MASK[a.donor % 4]))
    print("new key : k1=0x%04X k2=0x%04X  (%d records)" % (k1, k2, len(slots)))
    print("records : %d -> %d, file %d -> %d bytes" % (d0["count"], d1["count"], len(raw), len(new_raw)))
    print("data CRC: %04X %s" % (d1["crc_data_stored"], "OK" if d1["crc_data_stored"] == d1["crc_data_actual"] else "BAD"))
    print("file CRC: %04X %s" % (d1["crc_final_stored"], "OK" if d1["crc_final_stored"] == d1["crc_final_actual"] else "BAD"))

    # read the inserted records back
    for i, (k3, k4) in enumerate(slots):
        idx = d0["count"] + i
        ph = idx % 4
        rec = d1["records"][idx]
        rk1 = struct.unpack_from(">H", rec, 2)[0] ^ K1_MASK[ph]
        rk2 = struct.unpack_from(">H", rec, 4)[0] ^ K2_MASK[ph]
        rk3 = rec[7] ^ BYTE_MASK[ph]
        rk4 = rec[8] ^ BYTE_MASK[ph]
        ok = (rk1 == k1 and rk2 == k2 and rk3 == k3 and rk4 == k4)
        print("  idx=%3d k1=0x%04X k2=0x%04X k3=0x%02X k4=0x%02X %s"
              % (idx, rk1, rk2, rk3, rk4, "OK" if ok else "MISMATCH"))
        if not ok:
            return 1

    with open(a.out, "wb") as fh:
        fh.write(new_raw)
    print("wrote %s" % a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
