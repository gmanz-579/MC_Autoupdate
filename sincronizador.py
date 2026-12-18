# MC Autoupdate
# Compilar: python -m PyInstaller --onefile --noconsole --name "MC Autoupdate" --icon "%CD%\icono.ico" --distpath . --workpath %TEMP%\pyi --specpath %TEMP%\pyi sincronizador.py
import hashlib, json, os, subprocess, sys, tempfile, threading
from urllib.parse import quote
import tkinter as tk
from tkinter import filedialog, messagebox
import requests

NOMBRE = "MC Autoupdate"
EXE_EN_REPO = "MC Autoupdate.exe"
ARBOL_URL = "https://api.github.com/repos/gmanz-579/MC_Autoupdate/git/trees/main?recursive=1"
RAW_URL = "https://raw.githubusercontent.com/gmanz-579/MC_Autoupdate/main/"

APPDATA = os.getenv("APPDATA", os.path.expanduser("~"))
CONFIG = os.path.join(APPDATA, NOMBRE, "config.json")
MODS_POR_DEFECTO = os.path.join(APPDATA, ".minecraft", "mods")
ICONO_PNG = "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"


def huella(ruta):
    """Huella de un archivo igual a la que calcula GitHub (git blob sha1)."""
    h = hashlib.sha1(f"blob {os.path.getsize(ruta)}\0".encode())
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def listar():
    """Todos los archivos del repo (con subcarpetas), en una sola consulta."""
    r = requests.get(ARBOL_URL, timeout=30)
    r.raise_for_status()
    archivos = [e for e in r.json()["tree"] if e["type"] == "blob"]
    for e in archivos:
        e["download_url"] = RAW_URL + quote(e["path"])
    return archivos


def descargar(archivo, destino):
    """Descarga y verifica la huella. Si no coincide (caché de GitHub), lo descarta."""
    temporal = destino + ".part"
    with requests.get(archivo["download_url"], stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(temporal, "wb") as f:
            for bloque in r.iter_content(65536):
                f.write(bloque)
    if huella(temporal) != archivo["sha"]:
        os.remove(temporal)
        return False
    os.replace(temporal, destino)
    return True


def cargar_config():
    if os.path.exists(CONFIG):
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    return {}


def guardar_config(cfg):
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def auto_actualizar(archivos):
    """Si el .exe del repo es distinto a este, se reemplaza y se reinicia."""
    if not getattr(sys, "frozen", False):
        return False
    remoto = next((e for e in archivos if e["path"] == EXE_EN_REPO), None)
    exe = sys.executable
    if remoto is None or remoto["sha"] == huella(exe):
        return False
    nuevo = exe + ".new"
    if not descargar(remoto, nuevo):
        return False
    bat = os.path.join(tempfile.gettempdir(), "actualizar_mc_autoupdate.bat")
    with open(bat, "w") as f:
        f.write(f'@echo off\ntimeout /t 2 /nobreak >nul\n'
                f'move /y "{nuevo}" "{exe}"\nstart "" "{exe}"\ndel "%~f0"\n')
    subprocess.Popen(["cmd", "/c", bat], creationflags=subprocess.CREATE_NO_WINDOW)
    return True


def sincronizar_carpetas(archivos, carpeta_juego, estado):
    """Copia cualquier carpeta del repo (config, resourcepacks, shaderpacks, kubejs...)
    a la carpeta del juego, con la misma estructura. No borra lo que no esté en el repo."""
    for archivo in archivos:
        if "/" not in archivo["path"] or archivo["path"].startswith("mods/"):
            continue
        ruta = os.path.join(carpeta_juego, *archivo["path"].split("/"))
        if not os.path.exists(ruta) or huella(ruta) != archivo["sha"]:
            estado(f"Actualizando {archivo['path']}")
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            descargar(archivo, ruta)


def sincronizar(archivos, carpeta, estado):
    os.makedirs(carpeta, exist_ok=True)
    esperados = {e["path"][5:]: e for e in archivos
                 if e["path"].startswith("mods/") and e["path"].count("/") == 1
                 and e["path"].endswith(".jar")}

    for nombre in os.listdir(carpeta):
        if nombre.endswith(".jar") and nombre not in esperados:
            estado(f"Borrando {nombre}")
            os.remove(os.path.join(carpeta, nombre))

    for nombre, archivo in esperados.items():
        ruta = os.path.join(carpeta, nombre)
        if not os.path.exists(ruta) or huella(ruta) != archivo["sha"]:
            estado(f"Descargando {nombre}")
            descargar(archivo, ruta)


def main():
    cfg = cargar_config()
    cfg.setdefault("mods", MODS_POR_DEFECTO)

    ventana = tk.Tk()
    ventana.title(NOMBRE)
    ventana.geometry("460x160")
    ventana.resizable(False, False)
    icono = tk.PhotoImage(data=ICONO_PNG)
    ventana.iconphoto(True, icono)

    tk.Label(ventana, text="Carpeta de mods:").pack(pady=(12, 0))
    etiqueta_ruta = tk.Label(ventana, text=cfg["mods"], wraplength=440, fg="gray25")
    etiqueta_ruta.pack()
    etiqueta = tk.Label(ventana, text="", wraplength=440)
    etiqueta.pack(pady=4)
    botones = tk.Frame(ventana)
    botones.pack(pady=6)

    def estado(texto):
        ventana.after(0, lambda: etiqueta.config(text=texto))

    def cambiar_carpeta():
        elegida = filedialog.askdirectory(title="Elegí la carpeta mods", initialdir=cfg["mods"])
        if not elegida:
            return
        elegida = os.path.normpath(elegida)
        if os.path.basename(elegida).lower() != "mods":  # eligió la carpeta del juego
            elegida = os.path.join(elegida, "mods")
        cfg["mods"] = elegida
        guardar_config(cfg)
        etiqueta_ruta.config(text=elegida)

    def trabajo():
        try:
            archivos = listar()
            if auto_actualizar(archivos):
                ventana.after(0, ventana.destroy)
                return
            sincronizar(archivos, cfg["mods"], estado)
            sincronizar_carpetas(archivos, os.path.dirname(cfg["mods"]), estado)
            estado("Listo, ya podés abrir el juego.")
            ventana.after(2000, ventana.destroy)
        except Exception as e:
            ventana.after(0, lambda: messagebox.showerror(NOMBRE, f"No se pudo actualizar:\n{e}"))
            ventana.after(0, lambda: boton_actualizar.config(state="normal"))
            ventana.after(0, lambda: boton_cambiar.config(state="normal"))

    def actualizar():
        guardar_config(cfg)
        boton_actualizar.config(state="disabled")
        boton_cambiar.config(state="disabled")
        estado("Buscando actualizaciones...")
        threading.Thread(target=trabajo, daemon=True).start()

    boton_cambiar = tk.Button(botones, text="Cambiar carpeta...", width=18, command=cambiar_carpeta)
    boton_cambiar.pack(side="left", padx=6)
    boton_actualizar = tk.Button(botones, text="Actualizar", width=18, command=actualizar)
    boton_actualizar.pack(side="left", padx=6)

    ventana.mainloop()


if __name__ == "__main__":
    main()
