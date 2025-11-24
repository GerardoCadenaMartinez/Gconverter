from flask import Flask, request, jsonify, render_template_string
from yt_dlp import YoutubeDL
from pathlib import Path
import os

app = Flask(__name__)

# Carpeta de Descargas del usuario
CARPETA_DESCARGAS = str(Path.home() / "Downloads")
os.makedirs(CARPETA_DESCARGAS, exist_ok=True)

# HTML integrado
HTML = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Convertidor YouTube a MP3 Gconverter</title>
  <style>
    body { font-family: Arial; text-align: center; margin-top: 80px; }
    input { width: 60%; padding: 10px; font-size: 16px; }
    button { padding: 10px 20px; margin-top: 10px; font-size: 16px; cursor: pointer; }
  </style>
</head>
<body>
  <h1>🎵 Convertidor YouTube a MP3 Gconverter</h1>
  <input type="text" id="url" placeholder="Pega aquí el enlace de YouTube">
  <br>
  <button onclick="descargar()">Descargar MP3</button>
  <p id="mensaje"></p>
  <script>
    async function descargar() {
      const url = document.getElementById('url').value;
      const mensaje = document.getElementById('mensaje');
      const boton = document.querySelector('button');
      if (!url) { mensaje.innerText = 'Por favor, pega un enlace válido.'; return; }
      mensaje.innerText = 'Descargando... espera un momento ⏳';
      boton.disabled = true;
      try {
        const respuesta = await fetch('/descargar', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ url })
        });
        const data = await respuesta.json();
        if (data.exito) mensaje.innerText = '✅ ¡Listo! Archivo guardado en Descargas.';
        else mensaje.innerText = '❌ Ocurrió un error: ' + data.error;
      } catch (error) {
        mensaje.innerText = '⚠️ No se pudo conectar al servidor local.';
      }
      boton.disabled = false;
    }
  </script>
</body>
</html>"""

# Ruta para servir la página web
@app.route('/')
def index():
    return render_template_string(HTML)

# Ruta para descargar MP3
@app.route('/descargar', methods=['POST'])
def descargar():
    data = request.get_json()
    url = data.get('url')

    if not url:
        return jsonify({'exito': False, 'error': 'URL vacía'})

    opciones = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(CARPETA_DESCARGAS, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'ffmpeg_location': r'C:\ffmpeg\bin\ffmpeg.exe'  # <- Ajusta si tu ruta es diferente
    }

    try:
        with YoutubeDL(opciones) as ydl:
            ydl.download([url])
        return jsonify({'exito': True})
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True)
