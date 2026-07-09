# PeersPlus Usage Guide

PeersPlus is a lightweight BitTorrent learning client with a simple UI, tracker downloading, direct LAN downloading, and minimal LAN seeding for controlled tests.

## Requirements

- Windows PowerShell.
- Python 3.12.
- A local virtual environment in `.venv`.

## Setup

```powershell
cd D:\Torrent\PeersPlus
py -3.12 -m venv .venv
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
```

## Verify

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" -m unittest
```

Expected result:

```text
Ran 53 tests

OK
```

## UI Mode

Run:

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" pieces_ui.py
```

Or double-click:

```text
D:\Torrent\PeersPlus\run_ui.bat
```

The UI has three modes:

1. **Download from tracker**: uses the HTTP/HTTPS tracker inside the torrent file.
2. **Download from LAN peer**: connects directly to a PeersPlus seeder using `IP:port`.
3. **Seed on LAN**: serves a completed file to another PeersPlus downloader.

The UI shows progress percentage, speed, downloaded pieces, connected peers, and live logs.

## Tracker Download

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" peersplus.py -v "debian-13.5.0-amd64-netinst.iso.torrent"
```

The included Debian torrent is kept for legal testing.

## LAN Seeding Test

Use two computers on the same local network.

Computer A, the seeder:

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" peersplus.py -v --seed --file "D:\path\to\completed-file.iso" --host 0.0.0.0 --port 6889 "D:\path\to\file.torrent"
```

Computer B, the downloader:

```powershell
mkdir D:\Torrent\lan-download
cd D:\Torrent\lan-download
& "D:\Torrent\PeersPlus\.venv\Scripts\python.exe" "D:\Torrent\PeersPlus\peersplus.py" -v --peer "COMPUTER_A_IP:6889" "D:\path\to\file.torrent"
```

Replace `COMPUTER_A_IP` with the LAN IP of the seeding computer, for example `192.168.1.10`.

Allow Python through Windows Firewall on private networks if prompted.

## Supported Features

- Single-file torrent downloads.
- HTTP and HTTPS trackers.
- Direct LAN peer downloads.
- Minimal LAN seeding for tests.
- Progress bar, speed, pieces, peer count, and logs in the UI.

## Limitations

- No UDP tracker support.
- No magnet link support.
- No multi-file torrent support.
- No resume support.
- LAN seeding does not announce to public trackers.

## Useful Commands

Show CLI help:

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" peersplus.py --help
```

Run tests:

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" -m unittest
```

Check installed packages:

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" -m pip list
```

## Test Torrent

This file is included for testing:

```text
debian-13.5.0-amd64-netinst.iso.torrent
```

Only the torrent metadata file is included, not the Debian ISO.
