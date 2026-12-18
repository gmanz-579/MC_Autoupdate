# Sincronizador de mods
# Compilar: python -m PyInstaller --onefile --noconsole --distpath . --workpath %TEMP%\pyi --specpath %TEMP%\pyi sincronizador.py
import hashlib, json, os, subprocess, sys, tempfile, threading
import tkinter as tk
from tkinter import filedialog, messagebox
import requests

REPO_API = "https://api.github.com/repos/gmanz-579/MC_Autoupdate/contents"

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


def listar(carpeta=""):
    r = requests.get(f"{REPO_API}/{carpeta}", timeout=30)
    r.raise_for_status()
    return [e for e in r.json() if e["type"] == "file"]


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


def auto_actualizar():
    """Si el sincronizador.exe del repo es distinto a este, se reemplaza y se reinicia."""
    if not getattr(sys, "frozen", False):
        return False
    remoto = next((e for e in listar() if e["name"] == "sincronizador.exe"), None)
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


def sincronizar(carpeta, estado):
    os.makedirs(carpeta, exist_ok=True)
    esperados = {e["name"]: e for e in listar("mods") if e["name"].endswith(".jar")}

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
            if auto_actualizar():
                ventana.after(0, ventana.destroy)
                return
            sincronizar(cfg["mods"], estado)
            estado("Listo. Abriendo launcher...")
            if cfg.get("launcher") and os.path.exists(cfg["launcher"]):
                subprocess.Popen([cfg["launcher"]], cwd=os.path.dirname(cfg["launcher"]))
            ventana.after(1500, ventana.destroy)
        except Exception as e:
            ventana.after(0, lambda: messagebox.showerror("Error", f"No se pudo actualizar:\n{e}"))
            ventana.after(0, ventana.destroy)

    threading.Thread(target=trabajo, daemon=True).start()
    ventana.mainloop()


if __name__ == "__main__":
    main()
