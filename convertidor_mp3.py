"""
Convertidor de YouTube y MP4 a MP3 de alta calidad (320 kbps).
Guarda los archivos en la carpeta "MP3" del Escritorio.

Instalación (una sola vez), en la terminal o CMD:
    pip install yt-dlp imageio-ffmpeg

Uso:
    python convertidor_mp3.py

Usalo solo con contenido propio, con licencia libre (Creative Commons)
o que tengas permiso de descargar.
"""

import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import yt_dlp


# ---------- Carpeta de destino ----------
def encontrar_carpeta_mp3() -> Path:
    home = Path.home()
    escritorios = [
        home / "Desktop",
        home / "Escritorio",
        home / "OneDrive" / "Desktop",
        home / "OneDrive" / "Escritorio",
    ]
    for esc in escritorios:
        if (esc / "MP3").is_dir():
            return esc / "MP3"
    for esc in escritorios:
        if esc.is_dir():
            destino = esc / "MP3"
            destino.mkdir(exist_ok=True)
            return destino
    destino = home / "MP3"
    destino.mkdir(exist_ok=True)
    return destino


CARPETA_MP3 = encontrar_carpeta_mp3()
ARCHIVO_DESCARGAS = CARPETA_MP3 / ".yt-dlp-archive"


# ---------- ffmpeg ----------
def ubicacion_ffmpeg():
    import imageio_ffmpeg

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    if not Path(ffmpeg).is_file():
        raise FileNotFoundError(f"No se encontró el ejecutable de FFmpeg: {ffmpeg}")
    return ffmpeg


# ---------- Conversión ----------
def convertir(url: str, progreso_cb, estado_cb, fin_cb):
    def hook(d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                progreso_cb(d["downloaded_bytes"] / total * 100)
            estado_cb("Descargando audio...")
        elif d["status"] == "finished":
            progreso_cb(100)
            estado_cb("Convirtiendo a MP3 de alta calidad...")

    opciones = {
        "format": "bestaudio/best",
        "outtmpl": str(CARPETA_MP3 / "%(title)s.%(ext)s"),
        "download_archive": str(ARCHIVO_DESCARGAS),
        "noplaylist": True,
        "progress_hooks": [hook],
        "quiet": True,
        "no_warnings": True,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "320",
            },
            {"key": "FFmpegMetadata"},
        ],
    }
    try:
        opciones["ffmpeg_location"] = ubicacion_ffmpeg()
        with yt_dlp.YoutubeDL(opciones) as ydl:
            info = ydl.extract_info(url, download=True)
            titulo = info.get("title", "audio")
        fin_cb(True, f'El MP3 de "{titulo}" está listo en:\n{CARPETA_MP3}')
    except Exception as e:
        fin_cb(False, f"No se pudo convertir:\n{e}")


def convertir_mp4(archivo: str, progreso_cb, estado_cb, fin_cb):
    origen = Path(archivo)
    destino = CARPETA_MP3 / f"{origen.stem}.mp3"

    try:
        if not origen.is_file() or origen.suffix.lower() != ".mp4":
            raise ValueError("Seleccioná un archivo MP4 válido.")
        if destino.exists():
            raise FileExistsError(f"Ya existe un archivo con ese nombre:\n{destino}")

        progreso_cb(0)
        estado_cb("Convirtiendo MP4 a MP3 de 320 kbps...")
        resultado = subprocess.run(
            [
                ubicacion_ffmpeg(),
                "-hide_banner",
                "-loglevel",
                "error",
                "-nostdin",
                "-n",
                "-i",
                str(origen),
                "-map",
                "0:a:0",
                "-vn",
                "-codec:a",
                "libmp3lame",
                "-b:a",
                "320k",
                "-map_metadata",
                "0",
                "-id3v2_version",
                "3",
                str(destino),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        if resultado.returncode:
            raise RuntimeError(
                resultado.stderr.strip() or "FFmpeg no pudo procesar el archivo."
            )

        progreso_cb(100)
        fin_cb(True, f'El MP3 de "{origen.name}" está listo en:\n{CARPETA_MP3}')
    except Exception as e:
        fin_cb(False, f"No se pudo convertir:\n{e}")


# ---------- Interfaz ----------
class App(tk.Tk):
    FONDO = "#0b1020"
    PANEL = "#111a2b"
    TEXTO = "#f4f7fb"
    SECUNDARIO = "#9aa9bd"
    ACENTO = "#73e0c1"

    def __init__(self):
        super().__init__()
        self.title("MP3 Studio")
        self.geometry("620x470")
        self.minsize(560, 450)
        self.configure(bg=self.FONDO)

        self.estilo = ttk.Style(self)
        self.estilo.theme_use("clam")
        self.estilo.configure(
            "Studio.TFrame", background=self.PANEL, borderwidth=0
        )
        self.estilo.configure(
            "Studio.TLabel", background=self.PANEL, foreground=self.TEXTO,
            font=("Segoe UI", 10),
        )
        self.estilo.configure(
            "Muted.TLabel", background=self.PANEL, foreground=self.SECUNDARIO,
            font=("Segoe UI", 9),
        )
        self.estilo.configure(
            "Eyebrow.TLabel", background=self.FONDO, foreground=self.ACENTO,
            font=("Segoe UI Semibold", 9),
        )
        self.estilo.configure(
            "Title.TLabel", background=self.FONDO, foreground=self.TEXTO,
            font=("Segoe UI Semibold", 22),
        )
        self.estilo.configure(
            "Subtitle.TLabel", background=self.FONDO, foreground=self.SECUNDARIO,
            font=("Segoe UI", 10),
        )
        self.estilo.configure(
            "Studio.TEntry", fieldbackground="#0c1423", foreground=self.TEXTO,
            insertcolor=self.TEXTO, bordercolor="#26354a", lightcolor="#26354a",
            darkcolor="#26354a", padding=10,
        )
        self.estilo.configure(
            "Mode.TButton", background="#1a2639", foreground=self.SECUNDARIO,
            borderwidth=0, padding=(12, 9), font=("Segoe UI Semibold", 9),
        )
        self.estilo.map(
            "Mode.TButton",
            background=[("active", "#25344a")],
            foreground=[("active", self.TEXTO)],
        )
        self.estilo.configure(
            "SelectedMode.TButton", background="#263b4b", foreground=self.ACENTO,
            borderwidth=0, padding=(12, 9), font=("Segoe UI Semibold", 9),
        )
        self.estilo.configure(
            "Browse.TButton", background="#1a2639", foreground=self.TEXTO,
            borderwidth=0, padding=(12, 9), font=("Segoe UI Semibold", 9),
        )
        self.estilo.map("Browse.TButton", background=[("active", "#25344a")])
        self.estilo.configure(
            "Accent.TButton", background=self.ACENTO, foreground="#082018",
            borderwidth=0, padding=(16, 11), font=("Segoe UI Semibold", 10),
        )
        self.estilo.map(
            "Accent.TButton",
            background=[("active", "#9af0d8"), ("disabled", "#49665f")],
            foreground=[("disabled", "#d0ded9")],
        )
        self.estilo.configure(
            "Studio.Horizontal.TProgressbar",
            background=self.ACENTO,
            troughcolor="#26354a",
            bordercolor=self.PANEL,
            lightcolor=self.ACENTO,
            darkcolor=self.ACENTO,
        )

        self.modo = tk.StringVar(value="youtube")
        self.url = tk.StringVar()
        self.archivo = tk.StringVar()
        self.estado = tk.StringVar(value="Elegí cómo querés convertir tu audio.")

        contenido = ttk.Frame(self, padding=(32, 27, 32, 22))
        contenido.pack(fill="both", expand=True)

        ttk.Label(contenido, text="MP3  /  STUDIO", style="Eyebrow.TLabel").pack(
            anchor="w"
        )
        ttk.Label(contenido, text="Convertidor de audio", style="Title.TLabel").pack(
            anchor="w", pady=(5, 2)
        )
        ttk.Label(
            contenido,
            text="YouTube o MP4, en MP3 de alta calidad.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(0, 20))

        panel = ttk.Frame(contenido, style="Studio.TFrame", padding=20)
        panel.pack(fill="x")

        selector = ttk.Frame(panel, style="Studio.TFrame")
        selector.pack(fill="x", pady=(0, 18))
        self.boton_youtube = ttk.Button(
            selector, text="YouTube", command=lambda: self.cambiar_modo("youtube")
        )
        self.boton_youtube.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.boton_mp4 = ttk.Button(
            selector, text="Archivo MP4", command=lambda: self.cambiar_modo("mp4")
        )
        self.boton_mp4.pack(side="left", fill="x", expand=True, padx=(5, 0))

        self.etiqueta_entrada = ttk.Label(
            panel, text="Enlace del video", style="Studio.TLabel"
        )
        self.etiqueta_entrada.pack(anchor="w", pady=(0, 7))
        fila_entrada = ttk.Frame(panel, style="Studio.TFrame")
        fila_entrada.pack(fill="x")
        self.entrada = ttk.Entry(
            fila_entrada, textvariable=self.url, style="Studio.TEntry"
        )
        self.entrada.pack(side="left", fill="x", expand=True)
        self.boton_examinar = ttk.Button(
            fila_entrada, text="Elegir archivo", style="Browse.TButton",
            command=self.elegir_archivo,
        )

        self.menu_entrada = tk.Menu(self, tearoff=0)
        self.menu_entrada.add_command(label="Pegar", command=self.pegar_enlace)
        self.entrada.bind("<Control-v>", self.pegar_enlace)
        self.entrada.bind("<Control-V>", self.pegar_enlace)
        self.entrada.bind("<Shift-Insert>", self.pegar_enlace)
        self.entrada.bind("<Button-3>", self.mostrar_menu_entrada)

        self.boton = ttk.Button(
            panel, text="Convertir a MP3  →", style="Accent.TButton",
            command=self.iniciar,
        )
        self.boton.pack(fill="x", pady=(18, 14))

        self.barra = ttk.Progressbar(
            panel, maximum=100, style="Studio.Horizontal.TProgressbar"
        )
        self.barra.pack(fill="x", pady=(0, 8))
        ttk.Label(
            panel, textvariable=self.estado, style="Muted.TLabel", wraplength=500
        ).pack(anchor="w")

        ttk.Label(
            contenido, text=f"DESTINO   {CARPETA_MP3}", style="Muted.TLabel",
            wraplength=540,
        ).pack(anchor="w", pady=(15, 0))
        self.cambiar_modo("youtube")
        self.entrada.focus()

    def cambiar_modo(self, modo):
        self.modo.set(modo)
        if modo == "youtube":
            self.boton_youtube.configure(style="SelectedMode.TButton")
            self.boton_mp4.configure(style="Mode.TButton")
            self.etiqueta_entrada.configure(text="Enlace del video")
            self.entrada.configure(textvariable=self.url, state="normal")
            self.entrada.pack(side="left", fill="x", expand=True)
            self.boton_examinar.pack_forget()
            self.estado.set("Pegá un enlace de YouTube para empezar.")
        else:
            self.boton_mp4.configure(style="SelectedMode.TButton")
            self.boton_youtube.configure(style="Mode.TButton")
            self.etiqueta_entrada.configure(text="Archivo de video")
            self.entrada.configure(textvariable=self.archivo, state="readonly")
            self.entrada.pack(side="left", fill="x", expand=True)
            self.boton_examinar.pack(side="left", padx=(8, 0))
            self.estado.set("Elegí un archivo MP4 de tu computadora.")

    def elegir_archivo(self):
        archivo = filedialog.askopenfilename(
            title="Elegir archivo MP4",
            filetypes=[("Videos MP4", "*.mp4"), ("Todos los archivos", "*.*")],
        )
        if archivo:
            self.archivo.set(archivo)
            self.estado.set("Archivo listo para convertir a MP3.")

    def mostrar_menu_entrada(self, event):
        if self.modo.get() != "youtube":
            return "break"
        self.entrada.focus_set()
        try:
            self.menu_entrada.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu_entrada.grab_release()
        return "break"

    def pegar_enlace(self, event=None):
        if self.modo.get() != "youtube":
            return "break"
        entrada = event.widget if event else self.entrada
        try:
            texto = self.clipboard_get()
        except tk.TclError:
            messagebox.showwarning(
                "No se pudo pegar", "El portapapeles no contiene texto disponible."
            )
            return "break"

        if entrada.selection_present():
            entrada.delete("sel.first", "sel.last")
        entrada.insert(tk.INSERT, texto)
        return "break"

    def iniciar(self):
        if self.modo.get() == "youtube":
            valor = self.url.get().strip()
            if not valor.startswith(("http://", "https://")):
                messagebox.showwarning(
                    "Enlace inválido", "Pegá un enlace completo de YouTube."
                )
                return
            funcion = convertir
        else:
            valor = self.archivo.get().strip()
            if not valor:
                messagebox.showwarning(
                    "Falta el archivo", "Elegí un archivo MP4 para convertir."
                )
                return
            funcion = convertir_mp4

        self.boton.configure(state="disabled")
        self.boton_youtube.configure(state="disabled")
        self.boton_mp4.configure(state="disabled")
        self.boton_examinar.configure(state="disabled")
        self.entrada.configure(state="disabled")
        self.barra["value"] = 0
        self.estado.set("Iniciando conversión...")
        threading.Thread(
            target=funcion,
            args=(valor, self.set_progreso, self.set_estado, self.terminar),
            daemon=True,
        ).start()

    def set_progreso(self, valor):
        self.after(0, lambda: self.barra.configure(value=valor))

    def set_estado(self, texto):
        self.after(0, lambda: self.estado.set(texto))

    def terminar(self, ok, mensaje):
        def _fin():
            self.boton.configure(state="normal")
            self.boton_youtube.configure(state="normal")
            self.boton_mp4.configure(state="normal")
            self.boton_examinar.configure(state="normal")
            self.entrada.configure(
                state="normal" if self.modo.get() == "youtube" else "readonly"
            )
            self.estado.set(mensaje.split("\n")[0])
            if ok:
                if self.modo.get() == "youtube":
                    self.url.set("")
                else:
                    self.archivo.set("")
                messagebox.showinfo("Conversión terminada", mensaje)
            else:
                messagebox.showerror("Error", mensaje)

        self.after(0, _fin)


if __name__ == "__main__":
    App().mainloop()
