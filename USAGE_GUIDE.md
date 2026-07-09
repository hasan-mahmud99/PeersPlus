# Pieces Usage Guide

This repository is an experimental BitTorrent client written in Python with `asyncio`.

It is useful for learning how BitTorrent works and for trying simple single-file torrent downloads. It is not a full production torrent client.

## Installed Location

The project is installed here:

```powershell
D:\Torrent\pieces
```

The local Python virtual environment is here:

```powershell
D:\Torrent\pieces\.venv
```

## Supported Torrent Features

Pieces currently supports:

- Downloading torrent pieces, also called leeching.
- Contacting the torrent tracker periodically.
- Connecting to peers returned by the tracker.
- Downloading single-file torrents.
- Minimal LAN seeding for test use with a direct peer connection.

Pieces does not currently support:

- Public tracker seeding/announcing as a full production seeder.
- Multi-file torrents.
- Resuming interrupted downloads.
- Production-grade reliability, performance, or peer selection.

## Requirements

This setup uses:

- Windows PowerShell.
- Python 3.12 through the `py` launcher.
- A local virtual environment in `.venv`.

The dependency file was updated to use a modern `aiohttp` version because the original pinned version no longer imports on Python 3.12.

## First-Time Setup

The setup has already been done, but these are the commands if you need to recreate it.

Open PowerShell and run:

```powershell
cd D:\Torrent\pieces
py -3.12 -m venv .venv
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
```

## Verify The Installation

Run the test suite:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" -m unittest
```

Expected result:

```text
Ran 51 tests

OK
```

## Easy UI Mode

A simple graphical UI is included so you do not need to type commands.

Run it:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" pieces_ui.py
```

Or just double-click:

```text
D:\Torrent\pieces\run_ui.bat
```

In the UI:

1. Choose **Download from tracker**, **Download from LAN peer**, or **Seed on LAN**.
2. Click `Browse...` next to **Torrent** and select a `.torrent`.
3. For downloads, choose an **Output** folder.
4. For LAN seeding, choose the completed file in **Completed file**.
5. For LAN direct download, enter the seeder address in **LAN peer**, for example `192.168.1.10:6889`.
6. Click **Start Download**.
7. Watch the progress bar, speed, pieces, peer count, and live log.
8. Click **Stop** to stop.

Downloaded files are written to the selected output folder.

## LAN Seeding Test

This project now has a minimal direct LAN seeder for testing. It does not announce to public trackers. The downloader must connect directly to the seeder IP and port.

Use two computers on the same network.

Computer A, the seeder:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" pieces.py -v --seed --file "D:\path\to\completed-file.iso" --host 0.0.0.0 --port 6889 "D:\path\to\file.torrent"
```

Computer B, the downloader:

```powershell
mkdir D:\Torrent\lan-download
cd D:\Torrent\lan-download
& "D:\Torrent\pieces\.venv\Scripts\python.exe" "D:\Torrent\pieces\pieces.py" -v --peer "COMPUTER_A_IP:6889" "D:\path\to\file.torrent"
```

Replace `COMPUTER_A_IP` with the LAN IP of the seeding computer, such as `192.168.1.10`.

Windows Firewall may ask for permission. Allow Python on private networks for the seeding computer.

LAN seeding limitations:

- Single-file torrents only.
- Direct peer only; no tracker announce for seeding.
- No resume support.
- Best for small LAN tests and protocol learning.

## Download A Torrent

Use this format:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" pieces.py -v "path\to\file.torrent"
```

Example using one of the included test torrent files:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" pieces.py -v "tests\data\ubuntu-16.04-desktop-amd64.iso.torrent"
```

The `-v` flag enables verbose logging so you can see tracker and peer activity.

## Where Downloaded Files Go

Pieces writes the downloaded content using the output filename defined inside the `.torrent` metadata.

Usually, the file is created in the current working directory where you run the command. For this setup, that means:

```powershell
D:\Torrent\pieces
```

To keep downloads separate, create a folder and run the command from there while pointing back to `pieces.py` and the `.torrent` file.

Example:

```powershell
mkdir D:\Torrent\downloads
cd D:\Torrent\downloads
& "D:\Torrent\pieces\.venv\Scripts\python.exe" "D:\Torrent\pieces\pieces.py" -v "D:\Torrent\pieces\tests\data\ubuntu-16.04-desktop-amd64.iso.torrent"
```

## Stopping A Download

Press:

```text
Ctrl + C
```

Important: resume is not supported. If you stop a download before it finishes, Pieces does not continue from the previous progress later.

## Choosing Torrent Files

Use simple single-file `.torrent` files.

Avoid:

- Torrents containing folders or multiple files.
- Torrents that require private tracker authentication.
- Magnet links, because this client expects a `.torrent` file.
- Torrents where you need upload/seeding behavior.

## Troubleshooting

If `python` does not work, use the virtualenv Python directly:

```powershell
& "D:\Torrent\pieces\.venv\Scripts\python.exe" --version
```

If dependencies are missing, reinstall them:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
```

If the client hangs at startup, this is a known issue in the original project. Try again with a different torrent or stop with `Ctrl + C`.

If a torrent never starts downloading, common causes are:

- The tracker is offline.
- The torrent has no active peers.
- The torrent is multi-file and unsupported.
- Your firewall blocks peer connections.
- The tracker returns a peer format this project does not implement.

## Useful Commands

Run tests:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" -m unittest
```

Run the client with verbose logs:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" pieces.py -v "path\to\file.torrent"
```

Check installed packages:

```powershell
cd D:\Torrent\pieces
& ".venv\Scripts\python.exe" -m pip list
```

## Practical Recommendation

Use Pieces as a learning or experiment client only.

For normal torrent usage, use a mature client such as qBittorrent, Transmission, or Deluge. Pieces is intentionally minimal and lacks several features expected from a real torrent application.
