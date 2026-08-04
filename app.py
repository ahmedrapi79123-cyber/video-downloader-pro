import customtkinter as ctk
from tkinter import filedialog
import yt_dlp
import threading
from PIL import Image, ImageTk
import os
import json
import sys

# ==========================================
# مسارات الملفات (تعمل بعد التثبيت وأثناء التطوير)
# ==========================================
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# إعدادات المستخدم في ~/.config
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".config", "video-downloader-pro")
os.makedirs(CONFIG_DIR, exist_ok=True)
SETTINGS_FILE = os.path.join(CONFIG_DIR, "settings.json")

# ==========================================
# إعدادات الواجهة
# ==========================================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("500x600")
app.title("Video Downloader PRO")
app.resizable(False, False)

# ==========================================
# أيقونة النافذة
# ==========================================
icon_path = os.path.join(BASE_DIR, "icon.png")
if os.path.exists(icon_path):
    try:
        icon_img = ImageTk.PhotoImage(file=icon_path)
        app.iconphoto(True, icon_img)
    except Exception as e:
        print(f"Icon error: {e}")

# ==========================================
# متغيرات
# ==========================================
default_folder = "No folder selected"

if os.path.exists(SETTINGS_FILE):
    try:
        with open(SETTINGS_FILE, "r") as f:
            data = json.load(f)
            default_folder = data.get("download_folder", "No folder selected")
    except:
        pass

save_path = ctk.StringVar(value=default_folder)
quality = ctk.StringVar(value="best")

# ==========================================
# اختيار مكان الحفظ
# ==========================================
def choose_folder():
    folder = filedialog.askdirectory()
    if folder:
        save_path.set(folder)
        with open(SETTINGS_FILE, "w") as f:
            json.dump({"download_folder": folder}, f)

# ==========================================
# Progress Hook
# ==========================================
def hook(d):
    if d['status'] == 'downloading':
        downloaded = d.get('downloaded_bytes', 0)
        total = (
            d.get('total_bytes')
            or d.get('total_bytes_estimate')
            or 1
        )
        percent = downloaded / total
        progress.set(percent)
        percentage.configure(text=f"{int(percent * 100)}%")
        status.configure(text="Downloading...")
    elif d['status'] == 'finished':
        progress.set(1)
        percentage.configure(text="100%")
        status.configure(text="Download Completed ✅")


def reset_ui():
    progress.set(0)
    percentage.configure(text="0%")
    status.configure(text="Ready")
    download_btn.configure(state="normal")
    url_entry.delete(0, "end")

# ==========================================
# التحميل
# ==========================================
def download():
    url = url_entry.get().strip()

    if url == "":
        status.configure(text="Enter Video Link ❌")
        download_btn.configure(state="normal")
        return

    if save_path.get() == "No folder selected":
        status.configure(text="Choose Save Folder ❌")
        download_btn.configure(state="normal")
        return

    try:
        q = quality.get()

        if q == "mp3":
            opts = {
                'format': 'bestaudio/best',
                'outtmpl': f'{save_path.get()}/%(title)s.%(ext)s',
                'progress_hooks': [hook],
                'noplaylist': True,
                'quiet': True,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            }
        else:
            opts = {
                'format': q,
                'outtmpl': f'{save_path.get()}/%(title)s.%(ext)s',
                'progress_hooks': [hook],
                'noplaylist': True,
                'quiet': True,
            }

        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])

    except Exception as e:
        status.configure(text="Error ❌")
        print(e)

    finally:
        app.after(3000, reset_ui)

# ==========================================
# Thread
# ==========================================
def start_download():
    download_btn.configure(state="disabled")
    threading.Thread(target=download, daemon=True).start()

# ==========================================
# Header
# ==========================================
header = ctk.CTkFrame(app, corner_radius=0, height=58)
header.pack(fill="x")

title_lbl = ctk.CTkLabel(
    header,
    text="VIDEO DOWNLOADER PRO v0.4",
    font=("Arial", 16, "bold")
)
title_lbl.pack(pady=16)

# ==========================================
# Main Frame
# ==========================================
main = ctk.CTkFrame(app, corner_radius=16)
main.pack(padx=18, pady=14, fill="both", expand=True)

# ==========================================
# Link Section
# ==========================================
link_title = ctk.CTkLabel(main, text="Video Link", font=("Arial", 11, "bold"))
link_title.pack(anchor="w", padx=20, pady=(14, 3))

url_entry = ctk.CTkEntry(
    main,
    width=430,
    height=28,
    placeholder_text="Paste video link here..."
)
url_entry.pack(pady=6)

# ==========================================
# Folder Section
# ==========================================
folder_frame = ctk.CTkFrame(main, fg_color="transparent")
folder_frame.pack(pady=2)

folder_btn = ctk.CTkButton(
    folder_frame,
    text="📁 Folder",
    width=90,
    height=26,
    command=choose_folder
)
folder_btn.grid(row=0, column=0, padx=8)

folder_label = ctk.CTkLabel(
    folder_frame,
    textvariable=save_path,
    width=320,
    anchor="w",
    font=("Arial", 10)
)
folder_label.grid(row=0, column=1, padx=6)

# ==========================================
# Quality Section
# ==========================================
quality_title = ctk.CTkLabel(main, text="Download Quality", font=("Arial", 11, "bold"))
quality_title.pack(anchor="w", padx=20, pady=(14, 6))

quality_frame = ctk.CTkFrame(main)
quality_frame.pack(pady=4)

ctk.CTkRadioButton(
    quality_frame,
    text="High",
    variable=quality,
    value="best",
    font=("Arial", 11)
).grid(row=0, column=0, padx=12, pady=2)

ctk.CTkRadioButton(
    quality_frame,
    text="Low",
    variable=quality,
    value="worst",
    font=("Arial", 11)
).grid(row=0, column=1, padx=12)

ctk.CTkRadioButton(
    quality_frame,
    text="MP3 🎵",
    variable=quality,
    value="mp3",
    font=("Arial", 11)
).grid(row=0, column=2, padx=12)

# ==========================================
# Download Button
# ==========================================
download_btn = ctk.CTkButton(
    main,
    text="⬇  DOWNLOAD",
    width=150,
    height=30,
    font=("Arial", 12, "bold"),
    command=start_download
)
download_btn.pack(pady=8)

# ==========================================
# Supported Platforms
# ==========================================
apps_title = ctk.CTkLabel(main, text="Supported Platforms", font=("Arial", 11, "bold"))
apps_title.pack(anchor="w", padx=20, pady=(10, 6))

apps_frame = ctk.CTkFrame(main)
apps_frame.pack(pady=2)

def load_icon(name, size=(30, 30)):
    path = os.path.join(BASE_DIR, name)
    img = Image.open(path)
    return ctk.CTkImage(light_image=img, dark_image=img, size=size)

try:
    youtube_img  = load_icon("youtube.png")
    tiktok_img   = load_icon("tiktok.png")
    facebook_img = load_icon("facebook.png")
    icons_ok = True
except Exception as e:
    print(f"Icon load error: {e}")
    icons_ok = False

def make_platform_card(parent, col, icon_img, label_text):
    frame = ctk.CTkFrame(parent, width=110, height=80)
    frame.grid(row=0, column=col, padx=14, pady=4)
    frame.grid_propagate(False)
    if icon_img:
        ctk.CTkLabel(frame, text="", image=icon_img).pack(pady=(10, 2))
    ctk.CTkLabel(frame, text=label_text, font=("Arial", 11, "bold")).pack()

make_platform_card(apps_frame, 0, youtube_img  if icons_ok else None, "YouTube")
make_platform_card(apps_frame, 1, tiktok_img   if icons_ok else None, "TikTok")
make_platform_card(apps_frame, 2, facebook_img if icons_ok else None, "Facebook")

# ==========================================
# Progress
# ==========================================
progress = ctk.CTkProgressBar(main, width=390, height=8)
progress.pack(pady=(14, 4))
progress.set(0)

percentage = ctk.CTkLabel(main, text="0%", font=("Arial", 11, "bold"))
percentage.pack()

# ==========================================
# Status
# ==========================================
status = ctk.CTkLabel(main, text="Ready", font=("Arial", 11))
status.pack(pady=6)

# ==========================================
# تشغيل التطبيق
# ==========================================
app.mainloop()
