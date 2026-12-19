# MC Autoupdate
# Compilar: python -m PyInstaller --onefile --noconsole --name "MC Autoupdate" --icon "%CD%\icono.ico" --distpath . --workpath %TEMP%\pyi --specpath %TEMP%\pyi sincronizador.py
import base64, glob, hashlib, json, os, shutil, subprocess, sys, tempfile, threading
from urllib.parse import quote
import tkinter as tk
from tkinter import filedialog, messagebox
import requests
import recursos  # fondo y fuente embebidos

NOMBRE = "MC Autoupdate"
EXE_EN_REPO = "MC Autoupdate.exe"
LISTA_URL = "https://raw.githubusercontent.com/gmanz-579/MC_Autoupdate/lista/lista.json"
RAW_URL = "https://raw.githubusercontent.com/gmanz-579/MC_Autoupdate/main/"

APPDATA = os.getenv("APPDATA", os.path.expanduser("~"))
CONFIG = os.path.join(APPDATA, NOMBRE, "config.json")
MODS_POR_DEFECTO = os.path.join(APPDATA, ".minecraft", "mods")
FORGE_URL = ("https://maven.minecraftforge.net/net/minecraftforge/forge/1.20.1-47.4.32/"
             "forge-1.20.1-47.4.32-installer.jar")
FORGE_SHA1 = "f0cc7ca229a7df939e17357ebf8078401879bd29"
FORGE_MINIMO = (47, 4, 20)  # si ya tiene Forge 1.20.1 igual o más nuevo que este, no instala nada
ICONO_PNG = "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"


def huella(ruta):
    """Huella de un archivo igual a la que calcula GitHub (git blob sha1)."""
    h = hashlib.sha1(f"blob {os.path.getsize(ruta)}\0".encode())
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def listar():
    """Todos los archivos del repo (con subcarpetas), desde lista.json (lo genera GitHub Actions)."""
    r = requests.get(LISTA_URL, timeout=30)
    r.raise_for_status()
    archivos = r.json()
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
    if not getattr(sys, "frozen", False) or sys.platform != "win32":
        return False  # solo el .exe de Windows se autoactualiza
    exe = sys.executable
    if os.path.isdir(os.path.join(os.path.dirname(exe), ".git")):
        return False  # corre desde tu carpeta del repo: no se pisa con la versión de GitHub
    remoto = next((e for e in archivos if e["path"] == EXE_EN_REPO), None)
    if remoto is None or remoto["sha"] == huella(exe):
        return False
    nuevo = exe + ".new"
    if not descargar(remoto, nuevo):
        return False
    bat = os.path.join(tempfile.gettempdir(), "actualizar_mc_autoupdate.bat")
    with open(bat, "w") as f:
        f.write(f'@echo off\ntimeout /t 2 /nobreak >nul\n'
                f'move /y "{nuevo}" "{exe}"\nstart "" "{exe}"\ndel "%~f0"\n')
    # PYINSTALLER_RESET_ENVIRONMENT: que el .exe nuevo arranque como instancia independiente
    entorno = {**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"}
    subprocess.Popen(["cmd", "/c", bat], env=entorno, creationflags=subprocess.CREATE_NO_WINDOW)
    return True


def sincronizar_carpetas(archivos, carpeta_juego, estado):
    """Copia cualquier carpeta del repo (config, resourcepacks, shaderpacks, kubejs...)
    a la carpeta del juego, con la misma estructura. No borra lo que no esté en el repo.
    Devuelve cuántos archivos cambió."""
    cambios = 0
    for archivo in archivos:
        if "/" not in archivo["path"] or archivo["path"].startswith("mods/"):
            continue
        ruta = os.path.join(carpeta_juego, *archivo["path"].split("/"))
        if not os.path.exists(ruta) or huella(ruta) != archivo["sha"]:
            estado(f"Actualizando {archivo['path']}")
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            cambios += descargar(archivo, ruta)
    return cambios


def mandar_a_papelera(ruta):
    """Manda un archivo a la papelera de reciclaje de Windows (se puede recuperar)."""
    if sys.platform != "win32":
        os.remove(ruta)
        return
    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT),
                    ("pFrom", wintypes.LPCWSTR), ("pTo", wintypes.LPCWSTR),
                    ("fFlags", ctypes.c_ushort), ("fAnyOperationsAborted", wintypes.BOOL),
                    ("hNameMappings", ctypes.c_void_p), ("lpszProgressTitle", wintypes.LPCWSTR)]

    FO_DELETE, FOF_SILENT, FOF_NOCONFIRMATION, FOF_ALLOWUNDO, FOF_NOERRORUI = 3, 0x4, 0x10, 0x40, 0x400
    op = SHFILEOPSTRUCTW(wFunc=FO_DELETE, pFrom=os.path.abspath(ruta) + "\0",
                         fFlags=FOF_SILENT | FOF_NOCONFIRMATION | FOF_ALLOWUNDO | FOF_NOERRORUI)
    if ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)) != 0:
        raise OSError(f"No se pudo mandar a la papelera: {ruta}")


def mods_del_repo(archivos):
    """Mods del repo: los .jar, y los .jar.link (mods de más de 100 MB que se bajan de un link).
    La clave es siempre el nombre del .jar que tiene que quedar en la carpeta."""
    mods = {}
    for e in archivos:
        if not e["path"].startswith("mods/") or e["path"].count("/") != 1:
            continue
        nombre = e["path"][5:]
        if nombre.endswith(".jar"):
            mods[nombre] = e
        elif nombre.endswith(".jar.link"):
            mods[nombre[:-5]] = dict(e, link=True)
    return mods


def descargar_por_link(archivo, destino):
    """Baja el .jar desde la URL que tiene adentro el archivo .jar.link."""
    r = requests.get(archivo["download_url"], timeout=30)
    r.raise_for_status()
    url = r.text.strip().splitlines()[0].strip()
    temporal = destino + ".part"
    with requests.get(url, stream=True, timeout=60, headers={"User-Agent": "Mozilla/5.0"}) as r:
        r.raise_for_status()
        with open(temporal, "wb") as f:
            for bloque in r.iter_content(65536):
                f.write(bloque)
    with open(temporal, "rb") as f:
        if f.read(2) != b"PK":  # un .jar es un zip: si no empieza así, el link no era directo
            os.remove(temporal)
            raise RuntimeError(f"El link de {os.path.basename(destino)} no descarga un .jar")
    os.replace(temporal, destino)
    return True


def mods_ajenos(archivos, carpeta, instalados):
    """Los .jar de la carpeta que no son del modpack ni los instaló este programa antes."""
    if not os.path.isdir(carpeta):
        return []
    esperados = mods_del_repo(archivos)
    return sorted(n for n in os.listdir(carpeta)
                  if n.endswith(".jar") and n not in esperados and n not in instalados)


def sincronizar(archivos, carpeta, estado, enlaces):
    """Deja la carpeta mods igual a la del repo. Devuelve cuántos archivos cambió.
    enlaces: {nombre del .jar: huella del .jar.link con el que se bajó} (se guarda en la config)."""
    cambios = 0
    os.makedirs(carpeta, exist_ok=True)
    esperados = mods_del_repo(archivos)

    for nombre in os.listdir(carpeta):
        if nombre.endswith(".jar") and nombre not in esperados:
            estado(f"Borrando {nombre}")
            mandar_a_papelera(os.path.join(carpeta, nombre))
            cambios += 1

    for nombre, archivo in esperados.items():
        ruta = os.path.join(carpeta, nombre)
        if archivo.get("link"):
            if not os.path.exists(ruta) or enlaces.get(nombre) != archivo["sha"]:
                estado(f"Descargando {nombre}")
                cambios += descargar_por_link(archivo, ruta)
                enlaces[nombre] = archivo["sha"]
        elif not os.path.exists(ruta) or huella(ruta) != archivo["sha"]:
            estado(f"Descargando {nombre}")
            cambios += descargar(archivo, ruta)
    for nombre in list(enlaces):
        if nombre not in esperados or not esperados[nombre].get("link"):
            del enlaces[nombre]
    return cambios


class AvisoForge(Exception):
    """Problema con Forge que el usuario puede resolver solo (se muestra tal cual)."""


def forge_instalado(mc):
    for ruta in glob.glob(os.path.join(mc, "versions", "1.20.1-forge-*")):
        nombre = os.path.basename(ruta)
        try:
            version = tuple(int(x) for x in nombre.split("-forge-")[1].split("."))
        except ValueError:
            continue
        if version >= FORGE_MINIMO and os.path.exists(os.path.join(ruta, nombre + ".json")):
            return True
    return False


def buscar_java(mc):
    """Java que trae el launcher de Minecraft (el normal o el de Microsoft Store); si no, el del sistema."""
    bases = [os.path.join(mc, "runtime"),
             os.path.join(os.getenv("LOCALAPPDATA", ""), "Packages",
                          "Microsoft.4297127D64EC6_8wekyb3d8bbwe", "LocalCache", "Local", "runtime")]
    for patron in ("java-runtime-gamma", "*"):  # gamma = Java 17, el de Minecraft 1.20.1
        for base in bases:
            for java in glob.glob(os.path.join(base, patron, "*", "*", "bin", "java.exe")):
                return java
    return shutil.which("java")


def instalar_forge(mc, estado):
    """Instala Forge 1.20.1 en el launcher oficial si no está. Devuelve True si lo instaló."""
    if sys.platform != "win32" or forge_instalado(mc):
        return False
    if not any(os.path.exists(os.path.join(mc, f)) for f in
               ("launcher_profiles.json", "launcher_profiles_microsoft_store.json")):
        return False  # la carpeta no es del launcher oficial (CurseForge, Prism, etc.): no se toca
    java = buscar_java(mc)
    if not java:
        raise AvisoForge("No se encontró Java para instalar Forge.\n\nAbrí Minecraft 1.20.1 normal "
                         "(sin mods) una vez desde el launcher, cerralo y volvé a tocar Actualizar.")
    estado("Descargando Forge 1.20.1")
    jar = os.path.join(TEMP, "forge-installer.jar")
    r = requests.get(FORGE_URL, timeout=120)
    r.raise_for_status()
    if hashlib.sha1(r.content).hexdigest() != FORGE_SHA1:
        raise RuntimeError("el instalador de Forge descargado no coincide con el original")
    with open(jar, "wb") as f:
        f.write(r.content)
    estado("Instalando Forge 1.20.1 (puede tardar unos minutos)")
    p = subprocess.run([java, "-jar", jar, "--installClient", mc], cwd=TEMP, capture_output=True,
                       text=True, errors="replace", timeout=1800,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if p.returncode != 0 or not forge_instalado(mc):
        final = (p.stdout + p.stderr).strip().splitlines()[-5:]
        raise RuntimeError("el instalador de Forge falló: " + " | ".join(final))
    return True


def carpeta_temporal():
    """Carpeta temporal propia de esta ejecución. Así dos MC Autoupdate abiertos (o uno que
    se está cerrando tras autoactualizarse) no se pisan archivos que el otro tiene en uso."""
    import time
    for vieja in glob.glob(os.path.join(tempfile.gettempdir(), "mc_autoupdate_*")):
        # limpia las de ejecuciones anteriores (de más de 6 horas, para no tocar una abierta)
        if os.path.isdir(vieja) and time.time() - os.path.getmtime(vieja) > 6 * 3600:
            shutil.rmtree(vieja, ignore_errors=True)
    return tempfile.mkdtemp(prefix="mc_autoupdate_")


TEMP = None


def escribir_temporal(nombre, datos_b64):
    ruta = os.path.join(TEMP, nombre)
    with open(ruta, "wb") as f:
        f.write(base64.b64decode(datos_b64))
    return ruta


def cargar_fuente():
    """Registra la fuente Monocraft solo para este programa (no la instala en Windows)."""
    ruta = escribir_temporal("Monocraft.ttf", recursos.FUENTE_TTF)
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.gdi32.AddFontResourceExW(ruta, 0x10, 0)  # 0x10 = FR_PRIVATE


class Audio:
    """Clic y música a la vez con MCI de Windows (winsound no puede sonar dos cosas juntas)."""

    def __init__(self):
        self.ok = sys.platform == "win32"
        if not self.ok:
            return
        import ctypes
        self._mci = ctypes.windll.winmm.mciSendStringW
        clic = escribir_temporal("clic.wav", recursos.CLIC_WAV)
        musica = escribir_temporal("musica.mp3", recursos.MUSICA_MP3)
        self.mci(f'open "{clic}" type waveaudio alias clic')
        self.mci(f'open "{musica}" type mpegvideo alias musica')
        self.mci("setaudio musica volume to 350")  # música más baja que el clic (0 a 1000)

    def mci(self, comando):
        if self.ok:
            self._mci(comando, None, 0, None)

    def clic(self):
        self.mci("play clic from 0")

    def musica(self, sonar):
        self.mci("play musica repeat" if sonar else "pause musica")

    def cerrar(self):
        self.mci("close all")


def ya_abierto():
    """True si ya hay otro MC Autoupdate abierto (mutex con nombre de Windows)."""
    if sys.platform != "win32":
        return False
    import ctypes
    global _MUTEX  # se guarda para que el mutex viva mientras el programa está abierto
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _MUTEX = kernel32.CreateMutexW(None, False, "MC_Autoupdate_instancia")
    return ctypes.get_last_error() == 183  # ERROR_ALREADY_EXISTS


def main():
    global TEMP
    if ya_abierto():
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showinfo(NOMBRE, "MC Autoupdate ya está abierto.")
        return
    TEMP = carpeta_temporal()
    cfg = cargar_config()
    cfg.setdefault("musica", True)
    audio = Audio()
    cfg.setdefault("mods", MODS_POR_DEFECTO)

    cargar_fuente()
    ventana = tk.Tk()
    ventana.title(NOMBRE)
    ventana.resizable(False, False)
    icono = tk.PhotoImage(data=ICONO_PNG)
    ventana.iconphoto(True, icono)

    fondo = tk.PhotoImage(data=recursos.FONDO_PNG)
    ancho, alto = fondo.width(), fondo.height()
    x = (ventana.winfo_screenwidth() - ancho) // 2
    y = (ventana.winfo_screenheight() - alto) // 2
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")  # centrada en la pantalla

    lienzo = tk.Canvas(ventana, width=ancho, height=alto, highlightthickness=0, bd=0)
    lienzo.pack()
    lienzo.create_image(0, 0, image=fondo, anchor="nw")

    def texto(cx, cy, contenido, tam, color, ancho_max=None):
        """Texto con sombra, estilo Minecraft. Devuelve los dos ids (sombra, texto)."""
        fuente = ("Monocraft", tam)
        sombra = lienzo.create_text(cx + 2, cy + 2, text=contenido, font=fuente, fill="#3f3f3f",
                                    width=ancho_max, justify="center")
        frente = lienzo.create_text(cx, cy, text=contenido, font=fuente, fill=color,
                                    width=ancho_max, justify="center")
        return sombra, frente

    def cambiar_texto(ids, contenido):
        for i in ids:
            lienzo.itemconfig(i, text=contenido)

    texto(ancho // 2, 490, "Carpeta de mods", 16, "white")
    ids_ruta = texto(ancho // 2, 525, cfg["mods"], 11, "#d0d0d0", ancho - 60)
    ids_estado = texto(ancho // 2, 575, "", 12, "#ffff55", ancho - 60)

    botones = {}

    def boton(cx, cy, contenido, accion, w=280, h=48, tam=13):
        x0, y0, x1, y1 = cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2
        tag = "boton_" + contenido.replace(" ", "_")
        lienzo.create_rectangle(x0, y0, x1, y1, fill="#000000", outline="", tags=tag)
        cara = lienzo.create_rectangle(x0 + 2, y0 + 2, x1 - 2, y1 - 2, fill="#6f6f6f",
                                       outline="#a8a8a8", width=2, tags=tag)
        ids = texto(cx, cy, contenido, tam, "white")
        for i in ids:
            lienzo.addtag_withtag(tag, i)
        botones[contenido] = {"cara": cara, "texto": ids[1], "ids": ids, "tag": tag, "activo": True}

        def entrar(_):
            if botones[contenido]["activo"]:
                lienzo.itemconfig(cara, fill="#7e8bc0", outline="#c6cdf0")
                lienzo.config(cursor="hand2")

        def salir(_):
            if botones[contenido]["activo"]:
                lienzo.itemconfig(cara, fill="#6f6f6f", outline="#a8a8a8")
            lienzo.config(cursor="")

        def clic(_):
            if botones[contenido]["activo"]:
                audio.clic()
                accion()

        lienzo.tag_bind(tag, "<Enter>", entrar)
        lienzo.tag_bind(tag, "<Leave>", salir)
        lienzo.tag_bind(tag, "<Button-1>", clic)

    def habilitar(activo):
        for nombre, b in botones.items():
            if nombre == "musica":  # la música se puede silenciar siempre
                continue
            b["activo"] = activo
            lienzo.itemconfig(b["cara"], fill="#6f6f6f" if activo else "#3c3c3c",
                              outline="#a8a8a8" if activo else "#555555")
            lienzo.itemconfig(b["texto"], fill="white" if activo else "#8a8a8a")
        if not activo:
            lienzo.config(cursor="")

    def estado(contenido):
        ventana.after(0, lambda: cambiar_texto(ids_estado, contenido))

    def cambiar_carpeta():
        elegida = filedialog.askdirectory(title="Elegí la carpeta mods", initialdir=cfg["mods"])
        if not elegida:
            return
        elegida = os.path.normpath(elegida)
        if os.path.basename(elegida).lower() != "mods":  # eligió la carpeta del juego
            elegida = os.path.join(elegida, "mods")
        cfg["mods"] = elegida
        guardar_config(cfg)
        cambiar_texto(ids_ruta, elegida)

    def preguntar(mensaje):
        """Muestra una pregunta Sí/No desde el hilo de trabajo y espera la respuesta."""
        respuesta = {}
        listo = threading.Event()

        def mostrar_pregunta():
            respuesta["si"] = messagebox.askyesno(NOMBRE, mensaje, icon="warning")
            listo.set()

        ventana.after(0, mostrar_pregunta)
        listo.wait()
        return respuesta["si"]

    def cancelado():
        lienzo.itemconfig(ids_estado[1], fill="white")
        cambiar_texto(ids_estado, "Cancelado, no se tocó nada")
        habilitar(True)

    def trabajo():
        try:
            archivos = listar()
            if auto_actualizar(archivos):
                ventana.after(0, ventana.destroy)
                return
            ajenos = mods_ajenos(archivos, cfg["mods"], cfg.get("instalados", []))
            if ajenos and not preguntar(
                    f"La carpeta tiene mods, ¿proseguir?\n\n"
                    f"Hay {len(ajenos)} mod(s) que no son del modpack. "
                    f"Si seguís, se mandan a la papelera."):
                ventana.after(0, cancelado)
                return
            cambios = sincronizar(archivos, cfg["mods"], estado, cfg.setdefault("enlaces", {}))
            cambios += sincronizar_carpetas(archivos, os.path.dirname(cfg["mods"]), estado)
            cfg["instalados"] = sorted(mods_del_repo(archivos))
            guardar_config(cfg)
            forge, error_forge = False, None
            try:
                forge = instalar_forge(os.path.dirname(cfg["mods"]), estado)
            except AvisoForge as e:
                error_forge = str(e)
            except (requests.ConnectionError, requests.Timeout):
                error_forge = "No se pudo descargar Forge. Revisá tu conexión y volvé a tocar Actualizar."
            except Exception as e:
                error_forge = f"Error de MC Autoupdate al instalar Forge, contacte con Gonza.\n\nDetalle: {e}"
            ventana.after(0, lambda: terminado(cambios, forge, error_forge))
        except (requests.ConnectionError, requests.Timeout):
            estado("")
            ventana.after(0, lambda: messagebox.showerror(
                NOMBRE, "No se pudo conectar a internet. Revisá tu conexión y probá de nuevo."))
            ventana.after(0, lambda: habilitar(True))
        except Exception as e:
            # repo sin commit, lista.json faltante o rota, archivo que no está en GitHub, etc.
            estado("")
            ventana.after(0, lambda: messagebox.showerror(
                NOMBRE, f"Error de MC Autoupdate, contacte con Gonza.\n\nDetalle: {e}"))
            ventana.after(0, lambda: habilitar(True))

    def cerrar():
        audio.cerrar()
        ventana.destroy()

    def boton_cerrar():
        ventana.after(250, cerrar)  # deja sonar el clic antes de cerrar

    def mostrar(nombres, visible):
        for nombre in nombres:
            b = botones[nombre]
            lienzo.itemconfig(b["tag"], state="normal" if visible else "hidden")
            b["activo"] = visible
            lienzo.itemconfig(b["cara"], fill="#6f6f6f", outline="#a8a8a8")
            lienzo.itemconfig(b["texto"], fill="white")

    def terminado(cambios, forge=False, error_forge=None):
        if forge:
            lienzo.itemconfig(ids_estado[1], fill="#55ff55")
            cambiar_texto(ids_estado, "Instalado correctamente, Forge incluido")
        elif cambios:
            lienzo.itemconfig(ids_estado[1], fill="#55ff55")
            cambiar_texto(ids_estado, "Instalado correctamente")
        else:
            lienzo.itemconfig(ids_estado[1], fill="white")
            cambiar_texto(ids_estado, "No se actualizó, no hay ninguna actualización")
        mostrar(("Cambiar carpeta", "Actualizar"), False)
        mostrar(("Volver atrás", "Cerrar"), True)
        if forge:
            messagebox.showinfo(NOMBRE, "Forge 1.20.1 quedó instalado.\n\nEn el launcher elegí el "
                                "perfil \"forge\" para jugar. Si el launcher estaba abierto, "
                                "cerralo y abrilo de nuevo.")
        if error_forge:
            messagebox.showerror(NOMBRE, error_forge)

    def volver():
        mostrar(("Volver atrás", "Cerrar"), False)
        mostrar(("Cambiar carpeta", "Actualizar"), True)
        lienzo.itemconfig(ids_estado[1], fill="#ffff55")
        cambiar_texto(ids_estado, "")

    def alternar_musica():
        cfg["musica"] = not cfg["musica"]
        guardar_config(cfg)
        audio.musica(cfg["musica"])
        cambiar_texto(botones["musica"]["ids"], texto_musica())

    def texto_musica():
        return "Música: Sí" if cfg["musica"] else "Música: No"

    def actualizar():
        guardar_config(cfg)
        habilitar(False)
        lienzo.itemconfig(ids_estado[1], fill="#ffff55")
        estado("Buscando actualizaciones...")
        threading.Thread(target=trabajo, daemon=True).start()

    boton(ancho // 2 - 150, 640, "Cambiar carpeta", cambiar_carpeta)
    boton(ancho // 2 + 150, 640, "Actualizar", actualizar)
    boton(ancho // 2 - 150, 640, "Volver atrás", volver)
    boton(ancho // 2 + 150, 640, "Cerrar", boton_cerrar)
    mostrar(("Volver atrás", "Cerrar"), False)
    boton(ancho - 95, 22, "musica", alternar_musica, w=170, h=32, tam=10)
    cambiar_texto(botones["musica"]["ids"], texto_musica())

    ventana.protocol("WM_DELETE_WINDOW", cerrar)
    audio.musica(cfg["musica"])

    ventana.mainloop()


if __name__ == "__main__":
    main()
