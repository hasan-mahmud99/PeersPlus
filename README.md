# PeersPlus

PeersPlus is a lightweight Python BitTorrent client built for learning, testing, and LAN peer-to-peer experiments.

It can download single-file torrents from HTTP/HTTPS trackers, show progress through a simple desktop UI, and run a minimal LAN seeder so another computer can download directly from it.

This is not intended to replace a production torrent client. It is a practical protocol project for understanding tracker announces, peer handshakes, piece requests, piece verification, and simple peer serving.

## Features

- Single-file torrent downloading.
- HTTP and HTTPS tracker announce support.
- Direct LAN peer download mode.
- Minimal LAN seeding mode for test purposes.
- Tkinter desktop UI with progress bar, speed, pieces, peers, and logs.
- CLI mode for scripted testing.
- Python 3.12-compatible dependency setup.

## Current Limitations

- No UDP tracker support.
- No multi-file torrent support.
- No magnet link support.
- No resume support for interrupted downloads.
- LAN seeding does not announce to public trackers.
- Seeding is intentionally minimal and meant for LAN testing, not public swarm use.

## Project Structure

```text
PeersPlus/
  peersplus.py              CLI entry point
  pieces.py                 Compatibility CLI entry point
  pieces_ui.py              Desktop UI launcher
  run_ui.bat                Windows UI shortcut
  requirements.txt          Python dependencies
  USAGE_GUIDE.md            Detailed usage guide
  debian-13.5.0-amd64-netinst.iso.torrent
                            Test torrent file
  pieces/
    cli.py                  CLI argument handling
    client.py               Downloader and piece manager
    protocol.py             BitTorrent peer protocol messages
    seeder.py               Minimal LAN seeder
    torrent.py              Torrent metadata parser
    tracker.py              HTTP/HTTPS tracker client
    bencoding.py            Bencode encoder/decoder
  tests/                    Unit tests
```

## Setup

Use Python 3.12 on Windows PowerShell:

```powershell
cd D:\Torrent\PeersPlus
py -3.12 -m venv .venv
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
```

Run tests:

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" -m unittest
```

Expected result:

```text
Ran 53 tests

OK
```

## Run The UI

Double-click:

```text
run_ui.bat
```

Or run from PowerShell:

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" pieces_ui.py
```

The UI supports three modes:

- **Download from tracker**: downloads using the tracker inside the `.torrent` file.
- **Download from LAN peer**: connects directly to another PeersPlus seeder by IP and port.
- **Seed on LAN**: serves a completed file to another PeersPlus downloader on the same network.

## Download From Tracker

```powershell
cd D:\Torrent\PeersPlus
& ".venv\Scripts\python.exe" peersplus.py -v "debian-13.5.0-amd64-netinst.iso.torrent"
```

The included Debian torrent is kept in the repository for testing.

Downloaded files are written to the current working directory, or to the output folder selected in the UI.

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

If Windows Firewall asks for permission, allow Python on private networks on the seeding computer.

## CLI Reference

```powershell
& ".venv\Scripts\python.exe" peersplus.py --help
```

Common commands:

```powershell
# Tracker download
& ".venv\Scripts\python.exe" peersplus.py -v "file.torrent"

# LAN seeding
& ".venv\Scripts\python.exe" peersplus.py -v --seed --file "completed.iso" --host 0.0.0.0 --port 6889 "file.torrent"

# Direct LAN download
& ".venv\Scripts\python.exe" peersplus.py -v --peer "192.168.1.10:6889" "file.torrent"
```

## Test Torrent

The repository includes:

```text
debian-13.5.0-amd64-netinst.iso.torrent
```

This is included only as a legal public test torrent. The ISO itself is not stored in the repository.

## Notes

PeersPlus is designed as a learning project. Use legal torrents only, and use the LAN seeding mode for controlled tests between your own machines.
