import yt_dlp
from yt_dlp.utils import download_range_func  # core helper for ranges [web:11]
import tkinter as tk
from tkinter import messagebox

#A tool that converts snippets of a youtube video to mp4 using yt_dlp + download_ranges. [web:11]

def parse_time_to_seconds(t):
    """
    Accepts:
      - "SS"
      - "MM:SS"
      - "HH:MM:SS"
    Returns seconds as float.
    """
    t = str(t).strip()
    if not t:
        return 0.0
    if ":" not in t:
        return float(t)
    parts = t.split(":")
    parts = [float(p) for p in parts]
    if len(parts) == 3:
        h, m, s = parts
        return h * 3600 + m * 60 + s
    elif len(parts) == 2:
        m, s = parts
        return m * 60 + s
    else:
        raise ValueError("Invalid time format")

def download_yt_snippet(url, start_time, end_time, output_name="snippet"):
    """
    Downloads a specific section of a YouTube video to MP4 using yt_dlp + download_ranges. [web:11]
    start_time/end_time: seconds (float).
    """
    if end_time <= start_time:
        raise ValueError("end_time must be greater than start_time")

    ydl_opts = {
        # Use a single MP4 video+audio combo; avoids issues when cutting mid‑stream. [web:11]
        'format': 'best[ext=mp4]',
        # Use download_ranges callable instead of download_sections. [web:11]
        'download_ranges': download_range_func(None, [(start_time, end_time)]),
        'force_keyframes_at_cuts': True,  # precise cuts. [web:11]
        'outtmpl': f'{output_name}.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'mp4',
        }],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def on_download():
    url = url_entry.get().strip()
    start_str = start_entry.get().strip()
    end_str = end_entry.get().strip()
    name = name_entry.get().strip() or "my_snippet"

    if not url:
        messagebox.showerror("Error", "Please enter a YouTube URL.")
        return
    if not start_str or not end_str:
        messagebox.showerror("Error", "Please enter both start and end times.")
        return

    try:
        start_seconds = parse_time_to_seconds(start_str)
        end_seconds = parse_time_to_seconds(end_str)
    except ValueError as e:
        messagebox.showerror("Error", f"Invalid time format: {e}")
        return

    try:
        download_yt_snippet(url, start_seconds, end_seconds, name)
        messagebox.showinfo("Success", f"Snippet saved as {name}.mp4")
    except Exception as e:
        messagebox.showerror("Download error", str(e))

def main():
    global url_entry, start_entry, end_entry, name_entry

    root = tk.Tk()
    root.title("YouTube Snippet Downloader (yt_dlp)")

    # URL
    tk.Label(root, text="YouTube URL:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
    url_entry = tk.Entry(root, width=50)
    url_entry.grid(row=0, column=1, padx=5, pady=5)

    # Start time
    tk.Label(root, text="Start time (e.g. 30, 0:30, 00:00:30):").grid(row=1, column=0, sticky="e", padx=5, pady=5)
    start_entry = tk.Entry(root, width=20)
    start_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)

    # End time
    tk.Label(root, text="End time (e.g. 60, 1:00, 00:01:00):").grid(row=2, column=0, sticky="e", padx=5, pady=5)
    end_entry = tk.Entry(root, width=20)
    end_entry.grid(row=2, column=1, sticky="w", padx=5, pady=5)

    # Output name
    tk.Label(root, text="Output filename (no extension):").grid(row=3, column=0, sticky="e", padx=5, pady=5)
    name_entry = tk.Entry(root, width=30)
    name_entry.grid(row=3, column=1, sticky="w", padx=5, pady=5)

    # Download button
    download_btn = tk.Button(root, text="Download snippet", command=on_download)
    download_btn.grid(row=4, column=0, columnspan=2, pady=10)

    root.mainloop()

if __name__ == "__main__":
    main()
