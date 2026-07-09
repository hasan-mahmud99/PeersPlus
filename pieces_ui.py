#
# PeersPlus - Simple Tkinter UI launcher with progress and LAN seeding
#

import os
import re
import time
import threading
import subprocess
import queue
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox


REPO_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON_EXE = os.path.join(REPO_DIR, ".venv", "Scripts", "python.exe")
PEERSPLUS_PY = os.path.join(REPO_DIR, "peersplus.py")

PROGRESS_RE = re.compile(
    r'PROGRESS:\s*(\d+)/(\d+)\s+pieces\s+([\d.]+)%\s+bytes=(\d+)')
PIECE_RE = re.compile(
    r'(\d+)\s*/\s*(\d+)\s+pieces downloaded\s+([\d.]+)\s*%')
PEER_RE = re.compile(r'Connection open to peer:')


class PeersPlusUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PeersPlus - BitTorrent Downloader")
        self.root.geometry("800x620")
        self.root.minsize(680, 520)

        self.torrent_path = tk.StringVar()
        self.output_dir = tk.StringVar()
        self.output_dir.set(os.path.join(REPO_DIR, "downloads"))
        self.mode = tk.StringVar(value="download")
        self.seed_file = tk.StringVar()
        self.direct_peer = tk.StringVar()
        self.seed_host = tk.StringVar(value="0.0.0.0")
        self.seed_port = tk.StringVar(value="6889")

        self.proc = None
        self.log_queue = queue.Queue()

        self.last_bytes = 0
        self.last_time = 0
        self.total_pieces = 0
        self.total_bytes = 0
        self.peer_count = 0

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._poll_log_queue()

    def _build_ui(self):
        pad = {"padx": 8, "pady": 4}
        sel_frame = tk.LabelFrame(self.root, text="Setup")
        sel_frame.pack(fill="x", padx=8, pady=(8, 4))

        tk.Radiobutton(sel_frame, text="Download from tracker",
                       variable=self.mode, value="download").grid(
            row=0, column=0, columnspan=3, sticky="w", padx=8, pady=2)
        tk.Radiobutton(sel_frame, text="Download from LAN peer",
                       variable=self.mode, value="direct").grid(
            row=1, column=0, columnspan=3, sticky="w", padx=8, pady=2)
        tk.Radiobutton(sel_frame, text="Seed on LAN",
                       variable=self.mode, value="seed").grid(
            row=2, column=0, columnspan=3, sticky="w", padx=8, pady=2)

        tk.Label(sel_frame, text="Torrent:").grid(
            row=3, column=0, sticky="e", **pad)
        tk.Entry(sel_frame, textvariable=self.torrent_path,
                 width=62).grid(row=3, column=1, sticky="we", **pad)
        tk.Button(sel_frame, text="Browse...",
                  command=self._browse_torrent).grid(row=3, column=2, **pad)

        tk.Label(sel_frame, text="Output:").grid(
            row=4, column=0, sticky="e", **pad)
        tk.Entry(sel_frame, textvariable=self.output_dir,
                 width=62).grid(row=4, column=1, sticky="we", **pad)
        tk.Button(sel_frame, text="Browse...",
                  command=self._browse_output).grid(row=4, column=2, **pad)

        tk.Label(sel_frame, text="Completed file:").grid(
            row=5, column=0, sticky="e", **pad)
        tk.Entry(sel_frame, textvariable=self.seed_file,
                 width=62).grid(row=5, column=1, sticky="we", **pad)
        tk.Button(sel_frame, text="Browse...",
                  command=self._browse_seed_file).grid(row=5, column=2, **pad)

        tk.Label(sel_frame, text="LAN peer:").grid(
            row=6, column=0, sticky="e", **pad)
        tk.Entry(sel_frame, textvariable=self.direct_peer,
                 width=62).grid(row=6, column=1, sticky="we", **pad)
        tk.Label(sel_frame, text="example: 192.168.1.10:6889").grid(
            row=6, column=2, sticky="w", **pad)

        tk.Label(sel_frame, text="Seed bind:").grid(
            row=7, column=0, sticky="e", **pad)
        seed_bind = tk.Frame(sel_frame)
        seed_bind.grid(row=7, column=1, sticky="w", **pad)
        tk.Entry(seed_bind, textvariable=self.seed_host, width=18).pack(
            side="left")
        tk.Label(seed_bind, text=" port ").pack(side="left")
        tk.Entry(seed_bind, textvariable=self.seed_port, width=8).pack(
            side="left")

        sel_frame.grid_columnconfigure(1, weight=1)

        stats_frame = tk.LabelFrame(self.root, text="Progress")
        stats_frame.pack(fill="x", padx=8, pady=4)

        self.progress_var = tk.DoubleVar(value=0.0)
        self.progress_bar = ttk.Progressbar(
            stats_frame, variable=self.progress_var,
            maximum=100, length=680, mode="determinate")
        self.progress_bar.grid(row=0, column=0, columnspan=4,
                               sticky="we", padx=8, pady=(6, 2))

        self.pct_label = tk.Label(stats_frame, text="0.0%",
                                 font=("Consolas", 12, "bold"))
        self.pct_label.grid(row=1, column=0, padx=8, pady=2)

        self.speed_label = tk.Label(stats_frame, text="Speed: --",
                                    font=("Consolas", 10))
        self.speed_label.grid(row=1, column=1, padx=8, pady=2)

        self.pieces_label = tk.Label(stats_frame, text="Pieces: 0 / 0",
                                    font=("Consolas", 10))
        self.pieces_label.grid(row=1, column=2, padx=8, pady=2)

        self.peers_label = tk.Label(stats_frame, text="Peers: 0",
                                    font=("Consolas", 10))
        self.peers_label.grid(row=1, column=3, padx=8, pady=2)

        stats_frame.grid_columnconfigure(0, weight=1)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=6)
        self.start_btn = tk.Button(btn_frame, text="Start Download",
                                   command=self._start, width=18,
                                   bg="#4CAF50", fg="white",
                                   font=("Segoe UI", 9, "bold"))
        self.start_btn.pack(side="left", padx=6)
        self.stop_btn = tk.Button(btn_frame, text="Stop",
                                  command=self._stop, width=18,
                                  state="disabled",
                                  bg="#f44336", fg="white",
                                  font=("Segoe UI", 9, "bold"))
        self.stop_btn.pack(side="left", padx=6)

        log_frame = tk.LabelFrame(self.root, text="Log")
        log_frame.pack(fill="both", expand=True, padx=8, pady=(4, 8))

        self.log = scrolledtext.ScrolledText(
            log_frame, state="disabled",
            font=("Consolas", 9), height=14)
        self.log.pack(fill="both", expand=True, padx=4, pady=4)

    def _browse_torrent(self):
        path = filedialog.askopenfilename(
            title="Select .torrent file",
            filetypes=[("Torrent files", "*.torrent"), ("All files", "*.*")],
            initialdir=os.path.dirname(self.torrent_path.get()) or REPO_DIR)
        if path:
            self.torrent_path.set(path)

    def _browse_output(self):
        path = filedialog.askdirectory(
            title="Select output folder",
            initialdir=self.output_dir.get() or REPO_DIR)
        if path:
            self.output_dir.set(path)

    def _browse_seed_file(self):
        path = filedialog.askopenfilename(
            title="Select completed file to seed",
            filetypes=[("All files", "*.*")],
            initialdir=os.path.dirname(self.seed_file.get()) or REPO_DIR)
        if path:
            self.seed_file.set(path)

    def _start(self):
        torrent = self.torrent_path.get().strip()
        out_dir = self.output_dir.get().strip()
        mode = self.mode.get()

        if not torrent:
            messagebox.showwarning("Missing input",
                                   "Please choose a .torrent file.")
            return
        if not os.path.isfile(torrent):
            messagebox.showerror("Not found", f"File not found:\n{torrent}")
            return
        if mode != "seed" and not out_dir:
            messagebox.showwarning("Missing output",
                                   "Please choose an output folder.")
            return

        if mode != "seed":
            try:
                os.makedirs(out_dir, exist_ok=True)
            except OSError as e:
                messagebox.showerror("Output folder error", str(e))
                return

        if not os.path.isfile(PYTHON_EXE):
            messagebox.showerror("Python not found",
                                 f"Virtual env python not found:\n{PYTHON_EXE}")
            return

        self._reset_stats()
        self._log_line(f"Mode:     {mode}")
        self._log_line(f"Torrent:  {torrent}")
        if mode != "seed":
            self._log_line(f"Output:   {out_dir}")

        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")

        cmd = [PYTHON_EXE, PEERSPLUS_PY, "-v"]
        cwd = out_dir if mode != "seed" else REPO_DIR
        if mode == "seed":
            seed_file = self.seed_file.get().strip()
            if not os.path.isfile(seed_file):
                messagebox.showerror("Not found",
                                     f"Completed file not found:\n{seed_file}")
                self.start_btn.config(state="normal")
                self.stop_btn.config(state="disabled")
                return
            cmd += ["--seed", "--file", seed_file,
                    "--host", self.seed_host.get().strip() or "0.0.0.0",
                    "--port", self.seed_port.get().strip() or "6889",
                    torrent]
            self._log_line("Seeder is for LAN/direct peer testing only.")
        elif mode == "direct":
            peer = self.direct_peer.get().strip()
            if not peer:
                messagebox.showwarning("Missing LAN peer",
                                       "Enter peer as IP:port.")
                self.start_btn.config(state="normal")
                self.stop_btn.config(state="disabled")
                return
            cmd += ["--peer", peer, torrent]
        else:
            cmd += [torrent]

        threading.Thread(target=self._run_process, args=(cmd, cwd),
                         daemon=True).start()

    def _reset_stats(self):
        self.progress_var.set(0.0)
        self.pct_label.config(text="0.0%")
        self.speed_label.config(text="Speed: --")
        self.pieces_label.config(text="Pieces: 0 / 0")
        self.peers_label.config(text="Peers: 0")
        self.last_bytes = 0
        self.last_time = 0
        self.total_pieces = 0
        self.total_bytes = 0
        self.peer_count = 0

    def _run_process(self, cmd, cwd):
        try:
            creationflags = 0
            if os.name == "nt":
                creationflags = subprocess.CREATE_NO_WINDOW
            self.proc = subprocess.Popen(
                cmd, cwd=cwd,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                creationflags=creationflags)
            assert self.proc.stdout is not None
            for line in self.proc.stdout:
                self.log_queue.put(line.rstrip("\r\n"))
            self.proc.wait()
            code = self.proc.returncode
            self.log_queue.put(f"[Process exited with code {code}]")
        except Exception as e:
            self.log_queue.put(f"[Error launching process: {e}]")
        finally:
            self.proc = None
            self.log_queue.put("__DONE__")

    def _stop(self):
        if self.proc and self.proc.poll() is None:
            self._log_line("Stopping process...")
            try:
                self.proc.terminate()
            except Exception as e:
                self._log_line(f"[Error stopping: {e}]")
        else:
            self._log_line("Nothing to stop.")

    def _poll_log_queue(self):
        try:
            while True:
                line = self.log_queue.get_nowait()
                if line == "__DONE__":
                    self.start_btn.config(state="normal")
                    self.stop_btn.config(state="disabled")
                    break
                self._log_line(line)
                self._parse_line(line)
        except queue.Empty:
            pass
        self.root.after(120, self._poll_log_queue)

    def _parse_line(self, line):
        m = PROGRESS_RE.search(line)
        if not m:
            m = PIECE_RE.search(line)
        if m:
            have = int(m.group(1))
            total = int(m.group(2))
            pct = float(m.group(3))
            self.total_pieces = total
            self.progress_var.set(pct)
            self.pct_label.config(text=f"{pct:.1f}%")
            self.pieces_label.config(text=f"Pieces: {have} / {total}")

            bytes_dl = int(m.group(4)) if m.lastindex >= 4 else 0
            now = time.time()
            if self.last_time > 0 and bytes_dl > self.last_bytes:
                delta_bytes = bytes_dl - self.last_bytes
                delta_time = now - self.last_time
                if delta_time > 0:
                    speed = delta_bytes / delta_time
                    self.speed_label.config(
                        text=f"Speed: {self._fmt_speed(speed)}")
            if bytes_dl > 0:
                self.last_bytes = bytes_dl
                self.last_time = now
            return

        if PEER_RE.search(line):
            self.peer_count += 1
            self.peers_label.config(text=f"Peers: {self.peer_count}")

        if 'Unchoked by peer' in line:
            self._log_line(">>> Downloading started!")

    @staticmethod
    def _fmt_speed(speed):
        if speed < 1024:
            return f"{speed:.0f} B/s"
        elif speed < 1024 * 1024:
            return f"{speed / 1024:.1f} KB/s"
        else:
            return f"{speed / (1024 * 1024):.2f} MB/s"

    def _log_line(self, text):
        self.log.config(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def _on_close(self):
        self._stop()
        self.root.after(300, self.root.destroy)


def main():
    root = tk.Tk()
    PeersPlusUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
