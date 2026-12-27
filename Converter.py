
import os
import sys
import json
import uuid
import time
import queue
import sqlite3
import tempfile
import threading
import subprocess

from pathlib import Path
from datetime import datetime
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import customtkinter as ctk
import imageio_ffmpeg

from tkinter import filedialog, messagebox
from yt_dlp import YoutubeDL


# ============================================================
# UNIVERSAL MEDIA CONVERTER PRO V2.0.0
# Python | CustomTkinter | yt-dlp | FFmpeg | SQLite
# ============================================================


APP_NAME = "Universal Media Converter Pro"
APP_VERSION = "2.0.0"

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = DATA_DIR / "logs"

CONFIG_FILE = DATA_DIR / "config.json"
DATABASE_FILE = DATA_DIR / "history.db"

DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


# ============================================================
# THEME
# ============================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COLORS = {
    "background": "#0B1120",
    "sidebar": "#101A2D",
    "surface": "#162238",
    "surface_hover": "#1D2D47",
    "primary": "#3478F6",
    "primary_hover": "#2563EB",
    "text": "#E5ECF6",
    "muted": "#8998AD",
    "success": "#22C55E",
    "danger": "#EF4444",
    "warning": "#F59E0B",
    "border": "#263750"
}


# ============================================================
# LOCALIZATION
# ============================================================

LANGUAGES = {
    "Türkçe": {
        "dashboard": "Genel Bakış",
        "download": "İnternetten İndir",
        "converter": "Medya Dönüştür",
        "tasks": "Görev Merkezi",
        "history": "İşlem Geçmişi",
        "settings": "Ayarlar",
        "overview": "Genel Durum",
        "welcome": "Medya işlemlerinizi tek yerden yönetin.",
        "total": "Toplam İşlem",
        "completed": "Tamamlanan",
        "running": "Çalışan",
        "failed": "Başarısız",
        "quick": "Hızlı İşlemler",
        "new_download": "Yeni İndirme",
        "new_convert": "Yeni Dönüştürme",
        "url": "Medya URL'si",
        "format": "Çıktı Formatı",
        "resolution": "Maksimum Çözünürlük",
        "folder": "Çıktı Klasörü",
        "select_folder": "Klasör Seç",
        "start_download": "İndirmeyi Başlat",
        "select_files": "Dosya Seç",
        "files": "Seçilen Dosyalar",
        "start_convert": "Dönüştürmeyi Başlat",
        "empty_files": "Henüz dosya seçilmedi.",
        "task": "Görev",
        "type": "Tür",
        "status": "Durum",
        "progress": "İlerleme",
        "actions": "İşlemler",
        "cancel": "İptal Et",
        "clear_history": "Geçmişi Temizle",
        "language": "Uygulama Dili",
        "parallel": "Maksimum Paralel Görev",
        "appearance": "Görünüm",
        "output": "Varsayılan Çıktı Klasörü",
        "save": "Ayarları Kaydet",
        "ready": "Hazır",
        "pending": "Bekliyor",
        "processing": "İşleniyor",
        "success": "Tamamlandı",
        "error": "Başarısız",
        "cancelled": "İptal Edildi",
        "interrupted": "Kesintiye Uğradı",
        "no_tasks": "Henüz görev bulunmuyor.",
        "no_history": "Henüz işlem geçmişi bulunmuyor.",
        "settings_saved": "Ayarlar kaydedildi.",
        "invalid_url": "Lütfen geçerli bir URL girin.",
        "invalid_file": "Lütfen önce dosya seçin.",
        "queued": "Görev kuyruğa eklendi.",
        "ffmpeg": "FFmpeg Durumu",
        "available": "Kullanılabilir",
        "unavailable": "Bulunamadı",
        "about": "Hakkında",
        "version": "Sürüm",
        "search": "Arama",
        "all": "Tümü",
        "video": "Video",
        "audio": "Ses",
        "convert": "Dönüştürme",
        "download_type": "İndirme",
        "open_folder": "Çıktı Klasörünü Aç",
        "confirm_clear": "Bütün işlem geçmişi silinsin mi?",
        "cancelled_msg": "Görev iptal edildi."
    },

    "English": {
        "dashboard": "Dashboard",
        "download": "Internet Download",
        "converter": "Media Converter",
        "tasks": "Task Manager",
        "history": "History",
        "settings": "Settings",
        "overview": "Overview",
        "welcome": "Manage all your media operations in one place.",
        "total": "Total Tasks",
        "completed": "Completed",
        "running": "Running",
        "failed": "Failed",
        "quick": "Quick Actions",
        "new_download": "New Download",
        "new_convert": "New Conversion",
        "url": "Media URL",
        "format": "Output Format",
        "resolution": "Maximum Resolution",
        "folder": "Output Directory",
        "select_folder": "Select Folder",
        "start_download": "Start Download",
        "select_files": "Select Files",
        "files": "Selected Files",
        "start_convert": "Start Conversion",
        "empty_files": "No files selected.",
        "task": "Task",
        "type": "Type",
        "status": "Status",
        "progress": "Progress",
        "actions": "Actions",
        "cancel": "Cancel",
        "clear_history": "Clear History",
        "language": "Application Language",
        "parallel": "Maximum Parallel Tasks",
        "appearance": "Appearance",
        "output": "Default Output Directory",
        "save": "Save Settings",
        "ready": "Ready",
        "pending": "Pending",
        "processing": "Processing",
        "success": "Completed",
        "error": "Failed",
        "cancelled": "Cancelled",
        "interrupted": "Interrupted",
        "no_tasks": "No tasks available.",
        "no_history": "No history available.",
        "settings_saved": "Settings saved.",
        "invalid_url": "Please enter a valid URL.",
        "invalid_file": "Please select a file first.",
        "queued": "Task added to queue.",
        "ffmpeg": "FFmpeg Status",
        "available": "Available",
        "unavailable": "Not Found",
        "about": "About",
        "version": "Version",
        "search": "Search",
        "all": "All",
        "video": "Video",
        "audio": "Audio",
        "convert": "Conversion",
        "download_type": "Download",
        "open_folder": "Open Output Folder",
        "confirm_clear": "Delete all operation history?",
        "cancelled_msg": "Task cancelled."
    }
}


# ============================================================
# CONFIGURATION MANAGER
# ============================================================

class SettingsManager:

    DEFAULTS = {
        "language": "Türkçe",
        "appearance": "dark",
        "theme": "blue",
        "max_parallel_tasks": 2,
        "output_directory": str(Path.home() / "Downloads"),
        "save_history": True
    }

    def __init__(self):
        self.settings = self.load()

    def load(self):
        try:
            if CONFIG_FILE.exists():
                with open(CONFIG_FILE, "r", encoding="utf-8") as file:
                    saved = json.load(file)

                result = self.DEFAULTS.copy()
                result.update(saved)
                return result

        except (OSError, json.JSONDecodeError):
            pass

        return self.DEFAULTS.copy()

    def save(self):
        with open(CONFIG_FILE, "w", encoding="utf-8") as file:
            json.dump(
                self.settings,
                file,
                indent=4,
                ensure_ascii=False
            )

    def get(self, key):
        return self.settings.get(key)

    def set(self, key, value):
        self.settings[key] = value


# ============================================================
# DATABASE MANAGER
# ============================================================

class DatabaseManager:

    def __init__(self):
        self.lock = threading.Lock()
        self.initialize()

    def connect(self):
        return sqlite3.connect(DATABASE_FILE, timeout=15)

    def initialize(self):
        with self.connect() as db:

            db.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    task_type TEXT,
                    status TEXT,
                    output TEXT,
                    created_at TEXT,
                    completed_at TEXT,
                    error TEXT
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS task_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT,
                    message TEXT,
                    created_at TEXT
                )
            """)

            db.execute("""
                UPDATE tasks
                SET status = 'interrupted',
                    completed_at = ?
                WHERE status IN ('running', 'pending')
            """, (datetime.now().isoformat(timespec="seconds"),))

    def add_task(self, task):
        with self.lock:
            with self.connect() as db:
                db.execute("""
                    INSERT INTO tasks
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    task["id"],
                    task["name"],
                    task["type"],
                    "pending",
                    "",
                    task["created_at"],
                    "",
                    ""
                ))

    def update_task(self, task):
        with self.lock:
            with self.connect() as db:
                db.execute("""
                    UPDATE tasks
                    SET status = ?,
                        output = ?,
                        completed_at = ?,
                        error = ?
                    WHERE id = ?
                """, (
                    task["status"],
                    task.get("output", ""),
                    task.get("completed_at", ""),
                    task.get("error", ""),
                    task["id"]
                ))

    def log(self, task_id, message):
        with self.lock:
            with self.connect() as db:
                db.execute("""
                    INSERT INTO task_logs
                    (task_id, message, created_at)
                    VALUES (?, ?, ?)
                """, (
                    task_id,
                    str(message),
                    datetime.now().isoformat(timespec="seconds")
                ))

    def get_history(self):
        with self.connect() as db:
            return db.execute("""
                SELECT id, name, task_type, status,
                       output, created_at, completed_at, error
                FROM tasks
                ORDER BY created_at DESC
            """).fetchall()

    def statistics(self):
        with self.connect() as db:
            rows = db.execute("""
                SELECT status, COUNT(*)
                FROM tasks
                GROUP BY status
            """).fetchall()

        result = {
            "total": 0,
            "completed": 0,
            "running": 0,
            "failed": 0
        }

        for status, count in rows:
            result["total"] += count

            if status == "completed":
                result["completed"] += count
            elif status == "running":
                result["running"] += count
            elif status == "failed":
                result["failed"] += count

        return result

    def clear_history(self):
        with self.lock:
            with self.connect() as db:
                db.execute("DELETE FROM tasks")
                db.execute("DELETE FROM task_logs")


# ============================================================
# TASK MANAGER
# ============================================================

class TaskManager:

    def __init__(self, database, event_queue, max_workers=5):

        self.database = database
        self.events = event_queue

        self.executor = ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix="MediaWorker"
        )

        self.tasks = {}
        self.pending = deque()

        self.active_count = 0
        self.max_parallel = 2

        self.lock = threading.Lock()
        self.closed = False

    def add_task(self, task_type, name, data):

        task_id = str(uuid.uuid4())

        task = {
            "id": task_id,
            "name": name,
            "type": task_type,
            "data": data,
            "status": "pending",
            "progress": 0,
            "detail": "",
            "output": "",
            "error": "",
            "created_at": datetime.now().isoformat(
                timespec="seconds"
            ),
            "completed_at": "",
            "cancel_event": threading.Event()
        }

        self.database.add_task(task)

        with self.lock:
            self.tasks[task_id] = task
            self.pending.append(task_id)

        self.events.put(("refresh", task_id))
        return task_id

    def cancel_task(self, task_id):

        with self.lock:
            task = self.tasks.get(task_id)

            if not task:
                return

            if task["status"] not in ("pending", "running"):
                return

            task["cancel_event"].set()

            if task["status"] == "pending":
                task["status"] = "cancelled"
                task["completed_at"] = datetime.now().isoformat(
                    timespec="seconds"
                )

                self.database.update_task(task)

        self.events.put(("refresh", task_id))

    def schedule(self):

        with self.lock:

            if self.closed:
                return

            while (
                self.active_count < self.max_parallel
                and self.pending
            ):

                task_id = self.pending.popleft()
                task = self.tasks.get(task_id)

                if not task:
                    continue

                if task["cancel_event"].is_set():
                    continue

                self.active_count += 1
                task["status"] = "running"

                self.database.update_task(task)

                self.executor.submit(self._worker, task)

    def _worker(self, task):

        try:
            if task["type"] == "download":
                output = DownloadEngine.run(task, self.events)

            else:
                output = ConversionEngine.run(task, self.events)

            if task["cancel_event"].is_set():
                status = "cancelled"
            else:
                status = "completed"

            error = ""

        except Exception as exc:

            if task["cancel_event"].is_set():
                status = "cancelled"
                error = ""
            else:
                status = "failed"
                error = str(exc)

        else:
            error = ""

        task["status"] = status
        task["output"] = output if status == "completed" else ""
        task["error"] = error

        task["completed_at"] = datetime.now().isoformat(
            timespec="seconds"
        )

        self.database.update_task(task)

        if error:
            self.database.log(task["id"], error)

        self.events.put((
            "done",
            task["id"],
            status,
            error
        ))

    def shutdown(self):

        with self.lock:
            self.closed = True

            for task in self.tasks.values():
                if task["status"] in ("pending", "running"):
                    task["cancel_event"].set()

        self.executor.shutdown(
            wait=False,
            cancel_futures=True
        )


# ============================================================
# FILE UTILITIES
# ============================================================

def unique_output_path(directory, filename):

    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)

    path = directory / filename

    if not path.exists():
        return path

    stem = path.stem
    suffix = path.suffix

    index = 1

    while True:

        candidate = directory / f"{stem}_{index}{suffix}"

        if not candidate.exists():
            return candidate

        index += 1


# ============================================================
# DOWNLOAD ENGINE
# ============================================================

class DownloadCancelled(Exception):
    pass


class DownloadEngine:

    @staticmethod
    def run(task, events):

        data = task["data"]
        cancel = task["cancel_event"]

        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

        output_dir = Path(data["output_directory"])
        output_dir.mkdir(parents=True, exist_ok=True)

        fmt = data["format"]
        resolution = data["resolution"]

        audio_formats = [
            "mp3", "wav", "flac", "m4a"
        ]

        if fmt in audio_formats:

            options = {
                "format": "bestaudio/best",
                "outtmpl": str(
                    output_dir / "%(title).180B [%(id)s].%(ext)s"
                ),
                "noplaylist": True,
                "quiet": True,
                "no_warnings": True,
                "ffmpeg_location": ffmpeg_path,
                "overwrites": False,
                "postprocessors": [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": fmt,
                    "preferredquality": "192"
                }]
            }

        else:

            selector = "bv*+ba/b"

            if resolution != "Best":
                height = resolution.replace("p", "")
                selector = (
                    f"bv*[height<={height}]+ba/"
                    f"b[height<={height}]"
                )

            options = {
                "format": selector,
                "outtmpl": str(
                    output_dir / "%(title).180B [%(id)s].%(ext)s"
                ),
                "noplaylist": True,
                "quiet": True,
                "no_warnings": True,
                "ffmpeg_location": ffmpeg_path,
                "overwrites": False,
                "postprocessors": [{
                    "key": "FFmpegVideoConvertor",
                    "preferedformat": fmt
                }]
            }

        last_update = [0]

        def progress_hook(info):

            if cancel.is_set():
                raise DownloadCancelled("Download cancelled")

            if info["status"] == "downloading":

                now = time.monotonic()

                if now - last_update[0] < 0.25:
                    return

                last_update[0] = now

                total = (
                    info.get("total_bytes")
                    or info.get("total_bytes_estimate")
                    or 0
                )

                downloaded = info.get("downloaded_bytes", 0)

                percent = (
                    downloaded / total
                    if total > 0 else 0
                )

                speed = info.get("_speed_str", "N/A")

                events.put((
                    "progress",
                    task["id"],
                    min(percent, 1),
                    f"{percent * 100:.1f}% | {speed}"
                ))

            elif info["status"] == "finished":

                events.put((
                    "progress",
                    task["id"],
                    1,
                    "Birleştirme / Dönüştürme..."
                ))

        options["progress_hooks"] = [progress_hook]

        with YoutubeDL(options) as ydl:

            ydl.download([data["url"]])

        if cancel.is_set():
            raise DownloadCancelled()

        events.put((
            "progress",
            task["id"],
            1,
            "İndirme tamamlandı."
        ))

        return str(output_dir)


# ============================================================
# CONVERSION ENGINE
# ============================================================

class ConversionEngine:

    AUDIO_FORMATS = {
        "mp3": ["-c:a", "libmp3lame", "-q:a", "2"],
        "wav": ["-c:a", "pcm_s16le"],
        "flac": ["-c:a", "flac"],
        "m4a": ["-c:a", "aac", "-b:a", "192k"],
        "ogg": ["-c:a", "libvorbis", "-q:a", "5"]
    }

    VIDEO_FORMATS = {
        "mp4": [
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "23",
            "-c:a", "aac"
        ],
        "mkv": [
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "23",
            "-c:a", "aac"
        ],
        "avi": [
            "-c:v", "mpeg4",
            "-q:v", "5",
            "-c:a", "libmp3lame"
        ],
        "mov": [
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "23",
            "-c:a", "aac"
        ],
        "webm": [
            "-c:v", "libvpx-vp9",
            "-crf", "32",
            "-b:v", "0",
            "-c:a", "libopus"
        ]
    }

    @staticmethod
    def get_duration(ffmpeg, input_path):

        ffprobe = Path(ffmpeg).with_name(
            "ffprobe" + Path(ffmpeg).suffix
        )

        if not ffprobe.exists():
            return 0

        try:
            result = subprocess.run(
                [
                    str(ffprobe),
                    "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(input_path)
                ],
                capture_output=True,
                text=True,
                timeout=20,
                creationflags=(
                    subprocess.CREATE_NO_WINDOW
                    if os.name == "nt" else 0
                )
            )

            return float(result.stdout.strip())

        except (ValueError, OSError, subprocess.SubprocessError):
            return 0

    @staticmethod
    def run(task, events):

        data = task["data"]
        cancel = task["cancel_event"]

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

        input_path = Path(data["input"])
        fmt = data["format"]

        if not input_path.exists():
            raise FileNotFoundError(str(input_path))

        if input_path.suffix.lower() == f".{fmt}":
            raise ValueError(
                "Kaynak ve hedef format aynı. "
                "Farklı bir format seçin."
            )

        output = unique_output_path(
            data["output_directory"],
            input_path.stem + "_converted." + fmt
        )

        duration = ConversionEngine.get_duration(
            ffmpeg, input_path
        )

        command = [
            ffmpeg,
            "-hide_banner",
            "-loglevel", "error",
            "-y",
            "-i", str(input_path),
            "-progress", "pipe:1",
            "-stats_period", "0.5",
            "-nostats"
        ]

        audio_only = fmt in ConversionEngine.AUDIO_FORMATS

        if audio_only:
            command += ["-vn"]
            command += ConversionEngine.AUDIO_FORMATS[fmt]

        else:
            command += ConversionEngine.VIDEO_FORMATS[fmt]

        command += [str(output)]

        with tempfile.TemporaryFile(mode="w+t") as error_file:

            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=error_file,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=(
                    subprocess.CREATE_NO_WINDOW
                    if os.name == "nt" else 0
                )
            )

            try:

                while True:

                    if cancel.is_set():

                        process.terminate()

                        try:
                            process.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            process.wait()

                        raise DownloadCancelled()

                    line = process.stdout.readline()

                    if not line:

                        if process.poll() is not None:
                            break

                        continue

                    line = line.strip()

                    if line.startswith("out_time_ms=") and duration > 0:

                        try:
                            elapsed = (
                                int(line.split("=", 1)[1]) / 1_000_000
                            )

                            percent = min(
                                elapsed / duration,
                                0.99
                            )

                            events.put((
                                "progress",
                                task["id"],
                                percent,
                                f"{percent * 100:.1f}%"
                            ))

                        except ValueError:
                            pass

                return_code = process.wait()

                if return_code != 0:

                    error_file.seek(0)
                    error_message = error_file.read()[-2000:]

                    raise RuntimeError(
                        error_message or
                        f"FFmpeg exited with code {return_code}"
                    )

            finally:

                if process.poll() is None:
                    process.kill()
                    process.wait()

        events.put((
            "progress",
            task["id"],
            1,
            "Dönüştürme tamamlandı."
        ))

        return str(output)


# ============================================================
# MAIN APPLICATION
# ============================================================

class App(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title(f"{APP_NAME} V{APP_VERSION}")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(fg_color=COLORS["background"])

        self.settings = SettingsManager()
        self.database = DatabaseManager()

        self.events = queue.Queue()

        self.task_manager = TaskManager(
            self.database,
            self.events
        )

        self.task_manager.max_parallel = int(
            self.settings.get("max_parallel_tasks")
        )

        self.current_page = "dashboard"
        self.selected_files = []

        self.page_frame = None
        self.nav_buttons = {}

        self.ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

        ctk.set_appearance_mode(
            self.settings.get("appearance")
        )

        self.build_layout()
        self.show_page("dashboard")

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.after(150, self.process_events)
        self.after(500, self.update_scheduler)

    # --------------------------------------------------------
    # LOCALIZATION
    # --------------------------------------------------------

    def t(self, key):

        language = self.settings.get("language")

        return LANGUAGES.get(
            language,
            LANGUAGES["Türkçe"]
        ).get(key, key)

    # --------------------------------------------------------
    # LAYOUT
    # --------------------------------------------------------

    def build_layout(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=COLORS["sidebar"]
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.brand = ctk.CTkLabel(
            self.sidebar,
            text="◈  UNIVERSAL\n     MEDIA PRO",
            font=("Segoe UI", 19, "bold"),
            text_color="#FFFFFF",
            justify="left"
        )

        self.brand.pack(
            anchor="w",
            padx=20,
            pady=(28, 45)
        )

        self.nav_container = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        self.nav_container.pack(fill="x", padx=10)

        self.nav_items = [
            ("dashboard", "overview"),
            ("download", "download"),
            ("converter", "converter"),
            ("tasks", "tasks"),
            ("history", "history"),
            ("settings", "settings")
        ]

        for page, key in self.nav_items:

            button = ctk.CTkButton(
                self.nav_container,
                text=self.t(key),
                anchor="w",
                height=43,
                corner_radius=8,
                fg_color="transparent",
                hover_color=COLORS["surface_hover"],
                text_color=COLORS["muted"],
                font=("Segoe UI", 13),
                command=lambda p=page: self.show_page(p)
            )

            button.pack(fill="x", pady=3)
            self.nav_buttons[page] = button

        self.sidebar_bottom = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        self.sidebar_bottom.pack(
            side="bottom",
            fill="x",
            padx=18,
            pady=20
        )

        ctk.CTkLabel(
            self.sidebar_bottom,
            text=f"Universal Media Converter\nVersion {APP_VERSION}",
            font=("Segoe UI", 10),
            text_color=COLORS["muted"],
            justify="left"
        ).pack(anchor="w")

        self.main_area = ctk.CTkFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.header = ctk.CTkFrame(
            self.main_area,
            height=65,
            fg_color=COLORS["background"],
            corner_radius=0
        )

        self.header.pack(fill="x", padx=25, pady=(12, 0))
        self.header.pack_propagate(False)

        self.header_title = ctk.CTkLabel(
            self.header,
            text="Dashboard",
            font=("Segoe UI", 21, "bold"),
            text_color=COLORS["text"]
        )

        self.header_title.pack(side="left", padx=5)

        self.header_status = ctk.CTkLabel(
            self.header,
            text="● Ready",
            text_color=COLORS["success"],
            font=("Segoe UI", 12)
        )

        self.header_status.pack(side="right", padx=10)

        self.content = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent",
            corner_radius=0
        )

        self.content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

    # --------------------------------------------------------
    # PAGE NAVIGATION
    # --------------------------------------------------------

    def show_page(self, page):

        self.current_page = page

        for name, button in self.nav_buttons.items():

            if name == page:

                button.configure(
                    fg_color=COLORS["primary"],
                    text_color="#FFFFFF"
                )

            else:

                button.configure(
                    fg_color="transparent",
                    text_color=COLORS["muted"]
                )

        if self.page_frame:
            self.page_frame.destroy()

        self.page_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        self.page_frame.pack(
            fill="both",
            expand=True
        )

        title_key = {
            "dashboard": "overview",
            "download": "download",
            "converter": "converter",
            "tasks": "tasks",
            "history": "history",
            "settings": "settings"
        }[page]

        self.header_title.configure(
            text=self.t(title_key)
        )

        renderers = {
            "dashboard": self.page_dashboard,
            "download": self.page_download,
            "converter": self.page_converter,
            "tasks": self.page_tasks,
            "history": self.page_history,
            "settings": self.page_settings
        }

        renderers[page]()

    # --------------------------------------------------------
    # UI HELPERS
    # --------------------------------------------------------

    def create_card(self, parent, title, value, color):

        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["surface"],
            corner_radius=12,
            border_width=1,
            border_color=COLORS["border"]
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color=COLORS["muted"],
            font=("Segoe UI", 12)
        ).pack(anchor="w", padx=18, pady=(15, 5))

        label = ctk.CTkLabel(
            card,
            text=str(value),
            text_color=color,
            font=("Segoe UI", 29, "bold")
        )

        label.pack(anchor="w", padx=18, pady=(0, 15))

        return card, label

    def section_title(self, parent, text):

        ctk.CTkLabel(
            parent,
            text=text,
            font=("Segoe UI", 17, "bold"),
            text_color=COLORS["text"]
        ).pack(anchor="w", pady=(5, 12))

    def create_option(self, parent, label, values, default):

        ctk.CTkLabel(
            parent,
            text=label,
            font=("Segoe UI", 12),
            text_color=COLORS["muted"]
        ).pack(anchor="w", pady=(10, 5))

        option = ctk.CTkOptionMenu(
            parent,
            values=values,
            height=38,
            fg_color=COLORS["surface"],
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["surface"]
        )

        option.set(default)
        option.pack(fill="x", pady=(0, 5))

        return option

    def create_entry(self, parent, label, placeholder=""):

        ctk.CTkLabel(
            parent,
            text=label,
            font=("Segoe UI", 12),
            text_color=COLORS["muted"]
        ).pack(anchor="w", pady=(10, 5))

        entry = ctk.CTkEntry(
            parent,
            height=40,
            placeholder_text=placeholder,
            fg_color=COLORS["surface"],
            border_color=COLORS["border"]
        )

        entry.pack(fill="x")

        return entry

    def create_button(self, parent, text, command, color=None):

        return ctk.CTkButton(
            parent,
            text=text,
            command=command,
            height=40,
            corner_radius=8,
            fg_color=color or COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            font=("Segoe UI", 12, "bold")
        )

    # --------------------------------------------------------
    # DASHBOARD
    # --------------------------------------------------------

    def page_dashboard(self):

        page = self.page_frame

        ctk.CTkLabel(
            page,
            text="Welcome to Universal Media Converter",
            font=("Segoe UI", 24, "bold"),
            text_color=COLORS["text"]
        ).pack(anchor="w", pady=(12, 5))

        ctk.CTkLabel(
            page,
            text=self.t("welcome"),
            font=("Segoe UI", 12),
            text_color=COLORS["muted"]
        ).pack(anchor="w", pady=(0, 25))

        stats = self.database.statistics()

        cards_frame = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        cards_frame.pack(fill="x")

        values = [
            (self.t("total"), stats["total"], COLORS["text"]),
            (self.t("completed"), stats["completed"], COLORS["success"]),
            (self.t("running"), stats["running"], COLORS["primary"]),
            (self.t("failed"), stats["failed"], COLORS["danger"])
        ]

        self.dashboard_labels = {}

        for title, value, color in values:

            card, label = self.create_card(
                cards_frame,
                title,
                value,
                color
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=5
            )

            self.dashboard_labels[title] = label

        self.section_title(page, self.t("quick"))

        actions = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        actions.pack(fill="x")

        self.create_button(
            actions,
            self.t("new_download"),
            lambda: self.show_page("download")
        ).pack(side="left", padx=(0, 10))

        self.create_button(
            actions,
            self.t("new_convert"),
            lambda: self.show_page("converter")
        ).pack(side="left")

        self.section_title(page, "System Information")

        info = ctk.CTkFrame(
            page,
            fg_color=COLORS["surface"],
            corner_radius=12
        )

        info.pack(fill="x", pady=5)

        ffmpeg_status = (
            self.t("available")
            if os.path.exists(self.ffmpeg_path)
            else self.t("unavailable")
        )

        for label, value in [
            (self.t("version"), APP_VERSION),
            ("Python", sys.version.split()[0]),
            (self.t("ffmpeg"), ffmpeg_status),
            ("yt-dlp", self.get_package_version())
        ]:

            row = ctk.CTkFrame(
                info,
                fg_color="transparent"
            )

            row.pack(fill="x", padx=15, pady=8)

            ctk.CTkLabel(
                row,
                text=label,
                text_color=COLORS["muted"]
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=value,
                text_color=COLORS["text"]
            ).pack(side="right")

    @staticmethod
    def get_package_version():

        try:
            import yt_dlp.version
            return yt_dlp.version.__version__
        except Exception:
            return "Unknown"

    # --------------------------------------------------------
    # DOWNLOAD PAGE
    # --------------------------------------------------------

    def page_download(self):

        page = self.page_frame

        self.section_title(
            page,
            self.t("new_download")
        )

        form = ctk.CTkFrame(
            page,
            fg_color=COLORS["surface"],
            corner_radius=12
        )

        form.pack(fill="x", pady=5, padx=5)

        inner = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        inner.pack(fill="x", padx=20, pady=15)

        self.url_entry = self.create_entry(
            inner,
            self.t("url"),
            "https://..."
        )

        self.download_format = self.create_option(
            inner,
            self.t("format"),
            ["mp4", "mkv", "avi", "webm",
             "mp3", "wav", "flac", "m4a"],
            "mp4"
        )

        self.download_resolution = self.create_option(
            inner,
            self.t("resolution"),
            ["Best", "1080p", "720p", "480p", "360p"],
            "Best"
        )

        self.download_folder = self.create_entry(
            inner,
            self.t("folder")
        )

        self.download_folder.insert(
            0,
            self.settings.get("output_directory")
        )

        self.create_button(
            inner,
            self.t("select_folder"),
            lambda: self.select_folder(self.download_folder)
        ).pack(fill="x", pady=10)

        self.create_button(
            inner,
            self.t("start_download"),
            self.start_download
        ).pack(fill="x", pady=(15, 5))

        self.download_status = ctk.CTkLabel(
            page,
            text=self.t("ready"),
            text_color=COLORS["muted"]
        )

        self.download_status.pack(anchor="w", pady=15)

    def start_download(self):

        url = self.url_entry.get().strip()

        if not url or not (
            url.startswith("https://")
            or url.startswith("http://")
        ):

            self.download_status.configure(
                text=self.t("invalid_url"),
                text_color=COLORS["danger"]
            )

            return

        fmt = self.download_format.get()

        resolution = self.download_resolution.get()

        output = self.download_folder.get().strip()

        if not output:
            output = self.settings.get("output_directory")

        data = {
            "url": url,
            "format": fmt,
            "resolution": resolution,
            "output_directory": output
        }

        self.task_manager.add_task(
            "download",
            url[:70],
            data
        )

        self.download_status.configure(
            text=self.t("queued"),
            text_color=COLORS["success"]
        )

    # --------------------------------------------------------
    # CONVERTER PAGE
    # --------------------------------------------------------

    def page_converter(self):

        page = self.page_frame

        self.section_title(
            page,
            self.t("new_convert")
        )

        form = ctk.CTkFrame(
            page,
            fg_color=COLORS["surface"],
            corner_radius=12
        )

        form.pack(fill="x", padx=5, pady=5)

        inner = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        inner.pack(fill="x", padx=20, pady=15)

        self.selected_files_label = ctk.CTkLabel(
            inner,
            text=self.t("empty_files"),
            text_color=COLORS["muted"],
            wraplength=650,
            justify="left"
        )

        self.selected_files_label.pack(
            anchor="w",
            pady=(5, 10)
        )

        self.create_button(
            inner,
            self.t("select_files"),
            self.select_files
        ).pack(fill="x")

        self.convert_format = self.create_option(
            inner,
            self.t("format"),
            [
                "mp4", "mkv", "avi", "mov", "webm",
                "mp3", "wav", "flac", "m4a", "ogg"
            ],
            "mp4"
        )

        self.convert_folder = self.create_entry(
            inner,
            self.t("folder")
        )

        self.convert_folder.insert(
            0,
            self.settings.get("output_directory")
        )

        self.create_button(
            inner,
            self.t("select_folder"),
            lambda: self.select_folder(self.convert_folder)
        ).pack(fill="x", pady=10)

        self.create_button(
            inner,
            self.t("start_convert"),
            self.start_conversion
        ).pack(fill="x", pady=(15, 5))

    def select_files(self):

        paths = filedialog.askopenfilenames(
            title=self.t("select_files"),
            filetypes=[
                (
                    "Media Files",
                    "*.mp4 *.mkv *.avi *.mov *.webm "
                    "*.mp3 *.wav *.flac *.m4a *.ogg"
                ),
                ("All Files", "*.*")
            ]
        )

        if paths:

            self.selected_files = list(paths)

            self.selected_files_label.configure(
                text="\n".join(
                    os.path.basename(p)
                    for p in self.selected_files
                ),
                text_color=COLORS["text"]
            )

    def start_conversion(self):

        if not self.selected_files:

            messagebox.showwarning(
                APP_NAME,
                self.t("invalid_file")
            )

            return

        fmt = self.convert_format.get()

        output = self.convert_folder.get().strip()

        if not output:
            output = self.settings.get("output_directory")

        for input_path in self.selected_files:

            self.task_manager.add_task(
                "convert",
                os.path.basename(input_path),
                {
                    "input": input_path,
                    "format": fmt,
                    "output_directory": output
                }
            )

        self.selected_files.clear()

        self.selected_files_label.configure(
            text=self.t("empty_files"),
            text_color=COLORS["muted"]
        )

        self.header_status.configure(
            text=self.t("queued"),
            text_color=COLORS["success"]
        )

    # --------------------------------------------------------
    # TASK PAGE
    # --------------------------------------------------------

    def page_tasks(self):

        page = self.page_frame

        self.section_title(
            page,
            self.t("tasks")
        )

        self.task_scroll = ctk.CTkScrollableFrame(
            page,
            fg_color="transparent"
        )

        self.task_scroll.pack(
            fill="both",
            expand=True
        )

        self.render_tasks()

    def render_tasks(self):

        if not hasattr(self, "task_scroll"):
            return

        if not self.task_scroll.winfo_exists():
            return

        for widget in self.task_scroll.winfo_children():
            widget.destroy()

        tasks = list(self.task_manager.tasks.values())

        if not tasks:

            ctk.CTkLabel(
                self.task_scroll,
                text=self.t("no_tasks"),
                text_color=COLORS["muted"]
            ).pack(pady=40)

            return

        for task in reversed(tasks):

            card = ctk.CTkFrame(
                self.task_scroll,
                fg_color=COLORS["surface"],
                corner_radius=10
            )

            card.pack(
                fill="x",
                pady=5,
                padx=3
            )

            top = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            top.pack(
                fill="x",
                padx=14,
                pady=(12, 5)
            )

            ctk.CTkLabel(
                top,
                text=task["name"][:75],
                font=("Segoe UI", 12, "bold"),
                text_color=COLORS["text"]
            ).pack(side="left")

            status_text = self.t(
                {
                    "pending": "pending",
                    "running": "processing",
                    "completed": "success",
                    "failed": "error",
                    "cancelled": "cancelled"
                }.get(task["status"], task["status"])
            )

            status_color = {
                "pending": COLORS["warning"],
                "running": COLORS["primary"],
                "completed": COLORS["success"],
                "failed": COLORS["danger"],
                "cancelled": COLORS["muted"]
            }.get(task["status"], COLORS["muted"])

            ctk.CTkLabel(
                top,
                text=status_text,
                text_color=status_color
            ).pack(side="right")

            progress = ctk.CTkProgressBar(
                card,
                height=9,
                progress_color=COLORS["primary"]
            )

            progress.pack(fill="x", padx=14, pady=5)
            progress.set(task["progress"])

            bottom = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )

            bottom.pack(
                fill="x",
                padx=14,
                pady=(3, 12)
            )

            detail = task.get("detail", "")

            if task["error"]:
                detail = task["error"][:120]

            ctk.CTkLabel(
                bottom,
                text=detail or task["type"],
                text_color=COLORS["muted"],
                font=("Segoe UI", 10)
            ).pack(side="left")

            if task["status"] in ("pending", "running"):

                self.create_button(
                    bottom,
                    self.t("cancel"),
                    lambda tid=task["id"]: self.cancel_task(tid),
                    color=COLORS["danger"]
                ).pack(side="right")

    def cancel_task(self, task_id):

        self.task_manager.cancel_task(task_id)

        self.render_tasks()

    # --------------------------------------------------------
    # HISTORY PAGE
    # --------------------------------------------------------

    def page_history(self):

        page = self.page_frame

        top = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        top.pack(fill="x")

        self.section_title(
            top,
            self.t("history")
        )

        self.create_button(
            top,
            self.t("clear_history"),
            self.clear_history,
            color=COLORS["danger"]
        ).pack(side="right")

        self.history_scroll = ctk.CTkScrollableFrame(
            page,
            fg_color="transparent"
        )

        self.history_scroll.pack(
            fill="both",
            expand=True
        )

        self.render_history()

    def render_history(self):

        if not hasattr(self, "history_scroll"):
            return

        for widget in self.history_scroll.winfo_children():
            widget.destroy()

        records = self.database.get_history()

        if not records:

            ctk.CTkLabel(
                self.history_scroll,
                text=self.t("no_history"),
                text_color=COLORS["muted"]
            ).pack(pady=40)

            return

        for record in records:

            task_id, name, task_type, status, output, created, completed, error = record

            card = ctk.CTkFrame(
                self.history_scroll,
                fg_color=COLORS["surface"],
                corner_radius=9
            )

            card.pack(fill="x", pady=4)

            ctk.CTkLabel(
                card,
                text=name[:80],
                font=("Segoe UI", 12, "bold"),
                text_color=COLORS["text"]
            ).pack(anchor="w", padx=14, pady=(10, 3))

            info = f"{task_type}  |  {status}  |  {created}"

            ctk.CTkLabel(
                card,
                text=info,
                font=("Segoe UI", 10),
                text_color=COLORS["muted"]
            ).pack(anchor="w", padx=14, pady=(0, 8))

            if error:

                ctk.CTkLabel(
                    card,
                    text=error[:200],
                    text_color=COLORS["danger"],
                    font=("Segoe UI", 10),
                    wraplength=650
                ).pack(anchor="w", padx=14, pady=(0, 8))

            if output and Path(output).exists():

                ctk.CTkLabel(
                    card,
                    text=output,
                    text_color=COLORS["success"],
                    font=("Segoe UI", 10),
                    wraplength=650
                ).pack(anchor="w", padx=14, pady=(0, 8))

    def clear_history(self):

        if not messagebox.askyesno(
            APP_NAME,
            self.t("confirm_clear")
        ):
            return

        active = any(
            task["status"] in ("pending", "running")
            for task in self.task_manager.tasks.values()
        )

        if active:
            messagebox.showwarning(
                APP_NAME,
                "Aktif görevler varken geçmiş temizlenemez."
            )
            return

        self.database.clear_history()
        self.task_manager.tasks.clear()
        self.render_history()

    # --------------------------------------------------------
    # SETTINGS PAGE
    # --------------------------------------------------------

    def page_settings(self):

        page = self.page_frame

        self.section_title(
            page,
            self.t("settings")
        )

        form = ctk.CTkFrame(
            page,
            fg_color=COLORS["surface"],
            corner_radius=12
        )

        form.pack(fill="x", padx=5, pady=5)

        inner = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        inner.pack(fill="x", padx=20, pady=15)

        self.language_option = self.create_option(
            inner,
            self.t("language"),
            ["Türkçe", "English"],
            self.settings.get("language")
        )

        self.parallel_option = self.create_option(
            inner,
            self.t("parallel"),
            ["1", "2", "3", "4", "5"],
            str(self.settings.get("max_parallel_tasks"))
        )

        self.appearance_option = self.create_option(
            inner,
            self.t("appearance"),
            ["dark", "light", "system"],
            self.settings.get("appearance")
        )

        self.output_entry = self.create_entry(
            inner,
            self.t("output")
        )

        self.output_entry.insert(
            0,
            self.settings.get("output_directory")
        )

        self.create_button(
            inner,
            self.t("select_folder"),
            lambda: self.select_folder(self.output_entry)
        ).pack(fill="x", pady=10)

        self.create_button(
            inner,
            self.t("save"),
            self.save_settings
        ).pack(fill="x", pady=15)

        self.settings_status = ctk.CTkLabel(
            inner,
            text="",
            text_color=COLORS["success"]
        )

        self.settings_status.pack(pady=5)

    def save_settings(self):

        output = self.output_entry.get().strip()

        if not output:
            output = str(Path.home() / "Downloads")

        try:
            Path(output).mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            messagebox.showerror(APP_NAME, str(exc))
            return

        self.settings.set(
            "language",
            self.language_option.get()
        )

        self.settings.set(
            "max_parallel_tasks",
            int(self.parallel_option.get())
        )

        self.settings.set(
            "appearance",
            self.appearance_option.get()
        )

        self.settings.set(
            "output_directory",
            output
        )

        self.settings.save()

        self.task_manager.max_parallel = int(
            self.settings.get("max_parallel_tasks")
        )

        ctk.set_appearance_mode(
            self.settings.get("appearance")
        )

        self.settings_status.configure(
            text=self.t("settings_saved")
        )

        # Refresh translated interface.
        for page, button in self.nav_buttons.items():

            key = dict(self.nav_items)[page]

            button.configure(text=self.t(key))

        self.show_page(self.current_page)

    # --------------------------------------------------------
    # COMMON
    # --------------------------------------------------------

    def select_folder(self, entry):

        path = filedialog.askdirectory()

        if path:

            entry.delete(0, "end")
            entry.insert(0, path)

    def update_scheduler(self):

        if not self.winfo_exists():
            return

        self.task_manager.schedule()

        self.after(500, self.update_scheduler)

    def process_events(self):

        if not self.winfo_exists():
            return

        try:

            while True:

                event = self.events.get_nowait()

                event_type = event[0]

                if event_type == "progress":

                    _, task_id, percent, detail = event

                    task = self.task_manager.tasks.get(task_id)

                    if task:

                        task["progress"] = percent
                        task["detail"] = detail

                        if self.current_page == "tasks":
                            self.render_tasks()

                elif event_type == "done":

                    _, task_id, status, error = event

                    task = self.task_manager.tasks.get(task_id)

                    if task:
                        task["status"] = status
                        task["error"] = error

                        if status == "completed":
                            task["progress"] = 1

                    self.task_manager.active_count = max(
                        0,
                        self.task_manager.active_count - 1
                    )

                    self.header_status.configure(
                        text=self.t(
                            "success" if status == "completed"
                            else "error" if status == "failed"
                            else "cancelled"
                        ),
                        text_color=(
                            COLORS["success"]
                            if status == "completed"
                            else COLORS["danger"]
                            if status == "failed"
                            else COLORS["muted"]
                        )
                    )

                    if self.current_page == "tasks":
                        self.render_tasks()

                    elif self.current_page == "history":
                        self.render_history()

                    elif self.current_page == "dashboard":
                        self.show_page("dashboard")

                elif event_type == "refresh":

                    if self.current_page == "tasks":
                        self.render_tasks()

        except queue.Empty:
            pass

        self.after(150, self.process_events)

    def on_close(self):

        if messagebox.askyesno(
            APP_NAME,
            "Uygulama kapatılsın mı? Aktif görevler sonlandırılacak."
        ):

            self.task_manager.shutdown()
            self.destroy()


# ============================================================
# APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":

    try:

        app = App()
        app.mainloop()

    except Exception as error:

        import traceback

        traceback.print_exc()

        messagebox.showerror(
            APP_NAME,
            f"Uygulama başlatılamadı:\n{error}"
        )
