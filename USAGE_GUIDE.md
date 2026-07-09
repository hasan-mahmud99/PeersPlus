# PeersPlus Usage Guide

PeersPlus is a lightweight BitTorrent learning client with a simple UI, tracker downloading, direct LAN downloading, minimal LAN seeding, and a "send any file over LAN" mode.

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
Ran 54 tests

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
run_ui.bat
```

The UI has four modes. Only the fields relevant to the selected mode are shown.

### 1. Download from tracker

Fields: **Torrent file**, **Output folder**.

Downloads a torrent using the HTTP/HTTPS tracker inside the `.torrent` file.

### 2. Download from LAN peer

Fields: **Torrent file**, **Output folder**, **LAN peer**.

Connects directly to a PeersPlus seeder on your network. Enter the seeder address as `IP:port`, for example `192.168.1.10:6889`.

### 3. Seed on LAN

Fields: **Torrent file**, **File to seed**, **Seed bind**.

Serves a completed file to other PeersPlus peers. You need a `.torrent` that matches the file.

### 4. Send any file on LAN (auto-create torrent)

Fields: **File to send**, **Seed bind**.

Lets you transfer any single file over LAN without a pre-existing `.torrent`. PeersPlus auto-generates a `.torrent` for the selected file and starts seeding immediately.

The log shows the path of the generated `.torrent`. Copy that file to the downloader machine so it can connect.

The UI shows progress percentage, speed, downloaded pieces, connected peers, and live logs.

## Send Any File Over LAN

### Sender (Computer A)

1. Open the UI.
2. Select **Send any file on LAN (auto-create torrent)**.
3. Browse to any file, for example `D:\Movies\vacation.mp4`.
4. Click **Start**.
5. PeersPlus creates `vacation.mp4.torrent` and starts seeding.
6. Copy the generated `.torrent` file to the receiver.

### Receiver (Computer B)

1. Open the UI.
2. Select **Download from LAN peer**.
3. Browse to the `.torrent` file copied from the sender.
4. Choose an output folder.
5. Enter the sender address, for example `192.168.1.10:6889`.
6. Click **Start**.

This works for any single file: videos, images, documents, archives, etc.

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

## Create A Torrent For Any File

You can also create a `.torrent` manually from the CLI:

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" peersplus.py -v --create-torrent "D:\Movies\vacation.mp4" --output-torrent "vacation.mp4.torrent"
```

Then seed it:

```powershell
& ".venv\Scripts\python.exe" peersplus.py -v --seed --file "D:\Movies\vacation.mp4" --host 0.0.0.0 --port 6889 "vacation.mp4.torrent"
```

## Supported Features

- Single-file torrent downloads.
- HTTP and HTTPS trackers.
- Direct LAN peer downloads.
- Minimal LAN seeding for tests.
- Send any file over LAN with auto-created torrents.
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
