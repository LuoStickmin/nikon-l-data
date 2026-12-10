# Reading live lens info from a Nikon camera over PTP

Goal: read what the camera reports for the mounted lens — `Lens ID`, `Lens Sort`,
`Lens Type`, focal length, f-number — and correlate it with the `k1`/`k2` fields
of the L-data records. In particular this should help decode the `k1` high byte
and the `k2` low byte.

## Option A: Linux / WSL + gphoto2 (recommended)

```bash
sudo apt install gphoto2

# WSL: attach the USB device first (Windows admin PowerShell):
#   winget install usbipd
#   usbipd list
#   usbipd attach --wsl --busid <camera busid>

gphoto2 --auto-detect
bash tools/read_nikon_lens_ptp.sh > lens-ptp.txt
```

The script prints the camera summary, every lens/focal related config entry, and —
if `ptpcam` is installed — reads `0xD0E0` (Lens ID), `0xD0E1` (Lens Sort) and
`0xD0E2` (Lens Type) directly.

## Option B: native Windows + pyusb

1. `pip install pyusb`
2. Bind the camera to the **WinUSB** driver with [Zadig](https://zadig.akeo.ie/)
   (select the "Nikon ..." device -> WinUSB). Nikon's own software may stop
   recognizing the camera afterwards; the driver change is reversible.
3. Run:

```powershell
python tools/read_nikon_lens_ptp.py
```

The script reads `0xD0E0/0xD0E1/0xD0E2`, `0x5007 FNumber`, `0x5008 FocalLength`,
and prints the raw values of every readable Nikon private property
(0xD0C0-0xD0FF).

## What these properties mean

- `0xD0E0` **Lens ID**: the lens ID byte (our record `k1` low byte = it ^ 0x4E);
- `0xD0E1` **Lens Sort**, `0xD0E2` **Lens Type**: likely the source of the
  `k1` high byte / `k2`;
- `0x5008` focal length, `0x5007` f-number: confirm the current focal position;
- Nikon also has Min/Max Focal Length and Max Aperture at Min/Max Focal
  properties (named in libgphoto2); the script prints whatever 0xD0xx values
  it can read.

## What to do

Connect the camera with any lens (B005, or a known Nikon lens such as 18-70),
run either option, and send back the full output. We will then compare:

- whether `Lens ID` equals `k1` low byte ^ 0x4E;
- whether `Lens Sort/Type` equals the `k1` high byte / `k2` under some mask.

If they match, the record key for any lens (including B005) can be computed
directly, which completes the third-party lens adaptation.
