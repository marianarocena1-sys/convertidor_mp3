# Convertidor MP3

Aplicación de escritorio para convertir videos de YouTube y archivos MP4 a
MP3. Incluye una interfaz minimalista, descarga y conversión a 320 kbps.

## Características

- Convierte audio de un enlace de YouTube a MP3.
- Extrae la pista de audio de archivos MP4 locales.
- Usa FFmpeg y el codificador `libmp3lame` para generar MP3 a 320 kbps.
- Muestra el progreso de descarga y permite seleccionar el archivo desde la
  interfaz.
- Guarda los resultados en la carpeta `MP3` del Escritorio. Si no existe un
  Escritorio disponible, utiliza `MP3` dentro de la carpeta del usuario.
- Evita sobrescribir un MP3 existente al convertir un archivo local.

> **Calidad:** 320 kbps es la tasa de bits de salida. Convertir un audio de
> menor calidad a 320 kbps no recupera los detalles que ya se perdieron en el
> original.

## Requisitos

- Python 3.
- `yt-dlp` para la conversión desde YouTube.
- `imageio-ffmpeg`, que proporciona el ejecutable de FFmpeg.

Instala las dependencias desde una terminal:

```bash
python -m pip install yt-dlp imageio-ffmpeg
```

## Uso

Desde la carpeta del proyecto, ejecuta:

```bash
python convertidor_mp3.py
```

En la ventana, selecciona el modo **YouTube** o **Archivo MP4**. Para un MP4,
pulsa **Elegir archivo**, selecciona el video y luego **Convertir a MP3**.

## Aviso de uso

Utiliza la aplicación únicamente con contenido propio, con licencia que permita
su descarga o conversión, o para el que tengas autorización. Debes respetar los
términos de servicio de cada plataforma y la legislación aplicable.
