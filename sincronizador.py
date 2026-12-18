# Sincronizador de mods
# Compilar: python -m PyInstaller --onefile --noconsole --distpath . --workpath %TEMP%\pyi --specpath %TEMP%\pyi sincronizador.py
import hashlib, json, os, subprocess, sys, tempfile, threading
from urllib.parse import quote
import tkinter as tk
from tkinter import filedialog, messagebox
import requests

ARBOL_URL = "https://api.github.com/repos/gmanz-579/MC_Autoupdate/git/trees/main?recursive=1"
RAW_URL = "https://raw.githubusercontent.com/gmanz-579/MC_Autoupdate/main/"

APPDATA = os.getenv("APPDATA", os.path.expanduser("~"))
CONFIG = os.path.join(APPDATA, "SincronizadorMods", "config.json")
MODS_POR_DEFECTO = os.path.join(APPDATA, ".minecraft", "mods")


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


def primera_vez(cfg):
    """Solo la primera vez: carpeta de mods (si no está la de por defecto) y launcher."""
    cambio = False
    if "mods" not in cfg:
        if os.path.isdir(os.path.dirname(MODS_POR_DEFECTO)):  # existe .minecraft
            cfg["mods"] = MODS_POR_DEFECTO
        else:
            messagebox.showinfo("Sincronizador", "Elegí la carpeta mods de tu Minecraft.")
            cfg["mods"] = filedialog.askdirectory(title="Carpeta mods") or MODS_POR_DEFECTO
        cambio = True
    if "launcher" not in cfg:
        messagebox.showinfo("Sincronizador",
                            "Elegí el .exe de tu launcher para abrirlo después de actualizar.\n"
                            "(Si cancelás, solo se actualizan los mods.)")
        cfg["launcher"] = filedialog.askopenfilename(title="Tu launcher",
                                                     filetypes=[("Ejecutable", "*.exe")]) or ""
        cambio = True
    if cambio:
        guardar_config(cfg)


def auto_actualizar(archivos):
    """Si el sincronizador.exe del repo es distinto a este, se reemplaza y se reinicia."""
    if not getattr(sys, "frozen", False):
        return False
    remoto = next((e for e in archivos if e["path"] == "sincronizador.exe"), None)
    exe = sys.executable
    if remoto is None or remoto["sha"] == huella(exe):
        return False
    nuevo = exe + ".new"
    if not descargar(remoto, nuevo):
        return False
    bat = os.path.join(tempfile.gettempdir(), "actualizar_sincronizador.bat")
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
    ventana = tk.Tk()
    ventana.title("Sincronizador de mods")
    ventana.geometry("380x90")
    ventana.resizable(False, False)
    etiqueta = tk.Label(ventana, text="Buscando actualizaciones...", wraplength=360)
    etiqueta.pack(expand=True)

    cfg = cargar_config()
    primera_vez(cfg)

    def estado(texto):
        ventana.after(0, lambda: etiqueta.config(text=texto))

    def trabajo():
        try:
            archivos = listar()
            if auto_actualizar(archivos):
                ventana.after(0, ventana.destroy)
                return
            sincronizar(archivos, cfg["mods"], estado)
            sincronizar_carpetas(archivos, os.path.dirname(cfg["mods"]), estado)
            estado("Listo. Abriendo launcher...")
            if cfg.get("launcher") and os.path.exists(cfg["launcher"]):
                subprocess.Popen([cfg["launcher"]], cwd=os.path.dirname(cfg["launcher"]))
            ventana.after(1500, ventana.destroy)
        except Exception as e:
            def avisar_y_abrir():
                messagebox.showwarning("Sincronizador",
                                       f"No se pudo actualizar, se abre el launcher igual:\n{e}")
                if cfg.get("launcher") and os.path.exists(cfg["launcher"]):
                    subprocess.Popen([cfg["launcher"]], cwd=os.path.dirname(cfg["launcher"]))
                ventana.destroy()
            ventana.after(0, avisar_y_abrir)

    threading.Thread(target=trabajo, daemon=True).start()
    ventana.mainloop()


if __name__ == "__main__":
    main()
