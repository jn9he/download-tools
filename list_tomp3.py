#!/usr/bin/env python3
"""
GUI YouTube-to-MP3 downloader.

- User selects a text file with YouTube URLs (one per line).
- User selects an output folder.
- Script downloads each URL sequentially as MP3.

Requires:
    pip install yt-dlp
    ffmpeg installed on your system
"""

import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

try:
    import yt_dlp
except ImportError:
    print("yt-dlp is not installed. Install it with: pip install yt-dlp")
    sys.exit(1)


def download_mp3(urls_file: str, out_dir: str) -> None:
    urls_path = Path(urls_file)
    if not urls_path.is_file():
        messagebox.showerror("Error", f"URL file not found:\n{urls_file}")
        return

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": str(out_path / "%(title)s.%(ext)s"),
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "ignoreerrors": True,
        "nopart": True,
        "noplaylist": False,
    }

    with urls_path.open("r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]

    if not urls:
        messagebox.showwarning("No URLs", "No URLs found in file.")
        return

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for url in urls:
            status_var.set(f"Downloading: {url}")
            root.update_idletasks()
            try:
                ydl.download([url])
            except Exception as e:
                print(f"Failed to download {url}: {e}")

    status_var.set("Done!")


def select_urls_file():
    filename = filedialog.askopenfilename(
        title="Select URL list file",
        filetypes=(("Text files", "*.txt"), ("All files", "*.*")),
    )
    if filename:
        urls_entry_var.set(filename)


def select_output_folder():
    folder = filedialog.askdirectory(
        title="Select output folder",
    )
    if folder:
        out_entry_var.set(folder)


def start_download():
    urls_file = urls_entry_var.get().strip()
    out_dir = out_entry_var.get().strip()

    if not urls_file:
        messagebox.showwarning("Missing file", "Please select a URL list file.")
        return
    if not out_dir:
        messagebox.showwarning("Missing folder", "Please select an output folder.")
        return

    download_mp3(urls_file, out_dir)


# Build simple GUI
root = tk.Tk()
root.title("YouTube to MP3 (yt-dlp)")
root.resizable(False, False)

urls_entry_var = tk.StringVar()
out_entry_var = tk.StringVar()
status_var = tk.StringVar(value="Idle")

# URL file row
tk.Label(root, text="URL list file:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
tk.Entry(root, textvariable=urls_entry_var, width=45).grid(
    row=0, column=1, padx=5, pady=5
)
tk.Button(root, text="Browse...", command=select_urls_file).grid(
    row=0, column=2, padx=5, pady=5
)

# Output folder row
tk.Label(root, text="Output folder:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
tk.Entry(root, textvariable=out_entry_var, width=45).grid(
    row=1, column=1, padx=5, pady=5
)
tk.Button(root, text="Browse...", command=select_output_folder).grid(
    row=1, column=2, padx=5, pady=5
)

# Download button
tk.Button(root, text="Download MP3s", command=start_download).grid(
    row=2, column=0, columnspan=3, padx=5, pady=10
)

# Status label
tk.Label(root, textvariable=status_var, anchor="w").grid(
    row=3, column=0, columnspan=3, sticky="we", padx=5, pady=5
)

root.mainloop()
