#!/usr/bin/env bash
# Read Nikon lens information over PTP using gphoto2.
#
# Requirements:
#   - Linux, or WSL with USB attached via usbipd
#   - gphoto2 installed (sudo apt install gphoto2)
#   - Camera USB mode set to PTP (some models call it MTP/PTP)
#
# Usage:
#   bash read_nikon_lens_ptp.sh             # print device, summary, lens configs
#   bash read_nikon_lens_ptp.sh > out.txt   # save the output
set -u

if ! command -v gphoto2 >/dev/null 2>&1; then
  echo "gphoto2 not found. Install it first: sudo apt install gphoto2" >&2
  exit 1
fi

echo "==== 1. Detected cameras ===="
gphoto2 --auto-detect

echo
echo "==== 2. Camera summary (first 80 lines) ===="
gphoto2 --summary 2>&1 | sed -n '1,80p'

echo
echo "==== 3. Lens / focal / aperture related config entries ===="
KEYS=$(gphoto2 --list-config 2>/dev/null | grep -iE 'lens|focal|fnumber|d0e|d0d' || true)
echo "${KEYS:-(no matching config entries)}"

echo
echo "==== 4. Read each entry ===="
for k in ${KEYS}; do
  echo "--- ${k}"
  gphoto2 --get-config "${k}" 2>&1 | sed -n '1,20p'
  echo
done

echo
echo "==== 5. Read Nikon private properties directly (needs ptpcam/libptp2) ===="
# 0xD0E0 = Nikon Lens ID
# 0xD0E1 = Nikon Lens Sort
# 0xD0E2 = Nikon Lens Type
if command -v ptpcam >/dev/null 2>&1; then
  for p in 0xd0e0 0xd0e1 0xd0e2; do
    echo "--- property ${p}"
    ptpcam --show-property=${p} 2>&1
  done
else
  echo "(ptpcam not found; install libptp2 to read 0xD0E0/0xD0E2 directly)"
fi

echo
echo "==== 6. Nikon properties from the debug log (optional, verbose) ===="
echo "Run manually if needed: gphoto2 --debug --summary 2>&1 | grep -iE '0xd0e|0xd0d|lens'"
