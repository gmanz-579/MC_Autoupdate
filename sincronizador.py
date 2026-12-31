# MC Autoupdate
# Compilar: doble clic en compilar.bat
import base64, glob, hashlib, io, json, os, queue, re, shutil, subprocess, sys, tempfile, threading, webbrowser
from datetime import datetime
from urllib.parse import quote
import tkinter as tk
from tkinter import filedialog, messagebox
import requests
import recursos  # fondo y fuente embebidos
try:
    from PIL import Image, ImageEnhance, ImageFilter  # para agrandar el fondo con la ventana
except ImportError:
    Image = None  # sin Pillow funciona igual, pero el fondo queda en su tamaño original

NOMBRE = "MC Autoupdate"
EXE_EN_REPO = "MC Autoupdate.exe"
LISTA_URL = "https://raw.githubusercontent.com/gmanz-579/MC_Autoupdate/lista/lista.json"
VERSION_URL = "https://raw.githubusercontent.com/gmanz-579/MC_Autoupdate/lista/version.json"
RAW_URL = "https://raw.githubusercontent.com/gmanz-579/MC_Autoupdate/main/"

APPDATA = os.getenv("APPDATA", os.path.expanduser("~"))
CONFIG = os.path.join(APPDATA, NOMBRE, "config.json")
MODS_POR_DEFECTO = os.path.join(APPDATA, ".minecraft", "mods")
FORGE_URL = ("https://maven.minecraftforge.net/net/minecraftforge/forge/1.20.1-47.4.32/"
             "forge-1.20.1-47.4.32-installer.jar")
FORGE_SHA1 = "f0cc7ca229a7df939e17357ebf8078401879bd29"
FORGE_MINIMO = (47, 4, 20)  # si ya tiene Forge 1.20.1 igual o más nuevo que este, no instala nada
JAVA_MINIMO = 17
JAVA_WEB = "https://adoptium.net/temurin/releases/?version=17&os=windows&arch=x64&package=jre"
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


def fecha_version():
    """Fecha y hora en que se subió la última versión a GitHub, en la hora de esta PC (o None)."""
    try:
        r = requests.get(VERSION_URL, timeout=30)
        r.raise_for_status()
        fecha = datetime.fromisoformat(r.json()["fecha"].replace("Z", "+00:00"))
        return fecha.astimezone().strftime("%d/%m/%Y %H:%M")
    except (requests.RequestException, ValueError, KeyError):
        return None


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
        # las rutas van por variables de entorno: escritas en el .bat, la ñ y las tildes se rompen
        f.write('@echo off\ntimeout /t 2 /nobreak >nul\n'
                'move /y "%MCAU_NUEVO%" "%MCAU_EXE%"\nstart "" "%MCAU_EXE%"\ndel "%~f0"\n')
    # PYINSTALLER_RESET_ENVIRONMENT: que el .exe nuevo arranque como instancia independiente
    entorno = {**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1", "MCAU_NUEVO": nuevo, "MCAU_EXE": exe}
    subprocess.Popen(["cmd", "/c", bat], env=entorno, creationflags=subprocess.CREATE_NO_WINDOW)
    return True


def resultado(bajado, existia):
    if not bajado:
        return "Falta"  # GitHub todavía no publicó la versión nueva de ese archivo
    return "Actualizado" if existia else "Instalado"


def sincronizar_carpetas(archivos, carpeta_juego, estado, registrar):
    """Copia cualquier carpeta del repo (config, resourcepacks, shaderpacks, kubejs...)
    a la carpeta del juego, con la misma estructura. No borra lo que no esté en el repo."""
    for archivo in archivos:
        if "/" not in archivo["path"] or archivo["path"].startswith(("mods/", ".github/")):
            continue
        ruta = os.path.join(carpeta_juego, *archivo["path"].split("/"))
        existia = os.path.exists(ruta)
        if not existia or huella(ruta) != archivo["sha"]:
            estado(f"Actualizando {archivo['path']}")
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            registrar(resultado(descargar(archivo, ruta), existia), archivo["path"])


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


def sincronizar(archivos, carpeta, estado, registrar, enlaces):
    """Deja la carpeta mods igual a la del repo. Avisa cada cambio con registrar(tipo, nombre).
    enlaces: {nombre del .jar: huella del .jar.link con el que se bajó} (se guarda en la config)."""
    os.makedirs(carpeta, exist_ok=True)
    esperados = mods_del_repo(archivos)

    for nombre in os.listdir(carpeta):
        if nombre.endswith(".jar") and nombre not in esperados:
            estado(f"Borrando {nombre}")
            mandar_a_papelera(os.path.join(carpeta, nombre))
            registrar("Borrado", nombre)

    for nombre, archivo in esperados.items():
        ruta = os.path.join(carpeta, nombre)
        existia = os.path.exists(ruta)
        if archivo.get("link"):
            if not existia or enlaces.get(nombre) != archivo["sha"]:
                estado(f"Descargando {nombre}")
                registrar(resultado(descargar_por_link(archivo, ruta), existia), nombre)
                enlaces[nombre] = archivo["sha"]
        elif not existia or huella(ruta) != archivo["sha"]:
            estado(f"Descargando {nombre}")
            registrar(resultado(descargar(archivo, ruta), existia), nombre)
    for nombre in list(enlaces):
        if nombre not in esperados or not esperados[nombre].get("link"):
            del enlaces[nombre]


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


def version_java(java):
    """Número de versión principal de un java (8, 17, 21...), o 0 si no se puede ejecutar."""
    try:
        p = subprocess.run([java, "-version"], capture_output=True, text=True, errors="replace",
                           timeout=20, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        return 0
    m = re.search(r'version "(?:1\.)?(\d+)', p.stderr + p.stdout)
    return int(m.group(1)) if m else 0


def buscar_java(mc):
    """Primer Java 17 o más nuevo que haya en la PC (el del launcher de Minecraft o uno instalado)."""
    programas = [os.getenv(v) for v in ("ProgramFiles", "ProgramFiles(x86)")]
    local = os.getenv("LOCALAPPDATA", "")
    runtimes = [os.path.join(mc, "runtime"),
                os.path.join(local, "Packages", "Microsoft.4297127D64EC6_8wekyb3d8bbwe",
                             "LocalCache", "Local", "runtime")]
    runtimes += [os.path.join(p, "Minecraft Launcher", "runtime") for p in programas if p]
    candidatos = []
    for patron in ("java-runtime-gamma", "*"):  # gamma = Java 17, el de Minecraft 1.20.1
        for base in runtimes:
            candidatos += glob.glob(os.path.join(base, patron, "*", "*", "bin", "java.exe"))
    if os.getenv("JAVA_HOME"):
        candidatos.append(os.path.join(os.environ["JAVA_HOME"], "bin", "java"))
    if shutil.which("java"):
        candidatos.append(shutil.which("java"))
    for base in [p for p in programas if p] + [os.path.join(local, "Programs")]:
        for marca in ("Java", "Eclipse Adoptium", "Microsoft", "Zulu", "BellSoft", "Amazon Corretto"):
            candidatos += glob.glob(os.path.join(base, marca, "*", "bin", "java.exe"))
    for java in dict.fromkeys(candidatos):
        if version_java(java) >= JAVA_MINIMO:
            return java
    return None


def instalar_forge(mc, estado, java):
    """Instala Forge 1.20.1 en el launcher oficial si no está. Devuelve True si lo instaló."""
    if sys.platform != "win32" or forge_instalado(mc):
        return False
    if not any(os.path.exists(os.path.join(mc, f)) for f in
               ("launcher_profiles.json", "launcher_profiles_microsoft_store.json")):
        return False  # la carpeta no es del launcher oficial (CurseForge, Prism, etc.): no se toca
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


class Aviso(Exception):
    """Algo que el usuario puede resolver solo (se muestra tal cual)."""


# options: líneas de options.txt. hojas: calidad de hojas de Embeddium. luces: Sodium Dynamic Lights.
# shaders: False los apaga, None no los toca. humo: el de las fogatas (gasta mucho). minimapa: Xaero.
GRAFICOS = {
    "Potato": {
        "options": {"renderDistance": "6", "simulationDistance": "5", "entityDistanceScaling": "0.5",
                    "biomeBlendRadius": "0", "particles": "2", "renderClouds": '"false"',
                    "graphicsMode": "0", "ao": "false", "entityShadows": "false"},
        "hojas": "FAST", "luces": "OFF", "shaders": False, "humo": False, "minimapa": False},
    "Medio": {
        "options": {"renderDistance": "10", "simulationDistance": "8", "entityDistanceScaling": "1.0",
                    "biomeBlendRadius": "2", "particles": "1", "renderClouds": '"fast"',
                    "graphicsMode": "1", "ao": "true", "entityShadows": "true"},
        "hojas": "FAST", "luces": "FAST", "shaders": False, "humo": False, "minimapa": False},
    "Altos": {
        "options": {"renderDistance": "12", "simulationDistance": "10", "entityDistanceScaling": "1.5",
                    "biomeBlendRadius": "3", "particles": "0", "renderClouds": '"true"',
                    "graphicsMode": "1", "ao": "true", "entityShadows": "true"},
        "hojas": "FANCY", "luces": "REALTIME", "shaders": None, "humo": True, "minimapa": True},
}


MINECRAFT_ABIERTO = "Minecraft está abierto. Cerralo y probá de nuevo."


def minecraft_abierto(mc):
    """True si Minecraft está abierto: mientras corre, Windows no deja renombrar su log."""
    log = os.path.join(mc, "logs", "latest.log")
    if sys.platform != "win32" or not os.path.exists(log):
        return False
    try:
        os.rename(log, log)
        return False
    except PermissionError:
        return True


def cambiar_options(mc, nuevos):
    """Cambia solo esas líneas de options.txt (lo demás queda igual). Devuelve cuántas cambiaron.
    Antes guarda una copia en options_respaldo.txt."""
    if minecraft_abierto(mc):
        raise Aviso(MINECRAFT_ABIERTO)
    ruta = os.path.join(mc, "options.txt")
    lineas = ["version:3465"]  # 3465 = Minecraft 1.20.1
    if os.path.exists(ruta):
        shutil.copyfile(ruta, os.path.join(mc, "options_respaldo.txt"))
        with open(ruta, encoding="utf-8") as f:
            lineas = f.read().splitlines()
    faltan, cambios = dict(nuevos), 0
    for i, linea in enumerate(lineas):
        clave, _, valor = linea.partition(":")
        if clave in faltan:
            nuevo = faltan.pop(clave)
            if valor != nuevo:
                lineas[i] = f"{clave}:{nuevo}"
                cambios += 1
    lineas += [f"{c}:{v}" for c, v in faltan.items()]
    os.makedirs(mc, exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    return cambios + len(faltan)


def aplicar_teclas(mc):
    """Pone las teclas del modpack (config/defaultoptions/keybindings.txt) en options.txt."""
    ruta = os.path.join(mc, "config", "defaultoptions", "keybindings.txt")
    if not os.path.exists(ruta):
        raise Aviso("Todavía no están las teclas del modpack. Tocá Actualizar primero.")
    teclas = {}
    with open(ruta, encoding="utf-8") as f:
        for linea in f.read().splitlines():
            if linea.startswith("key_"):
                clave, _, valor = linea.partition(":")
                teclas[clave] = valor.removesuffix(":NONE")  # options.txt no escribe el NONE
    return cambiar_options(mc, teclas)


def reemplazar_en(ruta, patron, nuevo):
    """Reemplaza una línea de un archivo de config, si el archivo existe."""
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8", newline="") as f:
            contenido = f.read()
        with open(ruta, "w", encoding="utf-8", newline="") as f:
            f.write(re.sub(patron, nuevo, contenido, count=1, flags=re.M))


def tecla_minimapa(mc):
    """La M prende y apaga el minimapa, salvo que el jugador ya le haya puesto otra tecla
    o use la M para otra cosa."""
    tecla, eme, ruta = "key_gui.xaero_toggle_map", "key.keyboard.m", os.path.join(mc, "options.txt")
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            teclas = dict(l.split(":", 1) for l in f.read().splitlines() if l.startswith("key_") and ":" in l)
        ocupada = any(v == eme for c, v in teclas.items() if c != "key_gui.xaero_open_map")
        if ocupada or teclas.get(tecla, "key.keyboard.unknown") != "key.keyboard.unknown":
            return {}
    return {tecla: eme}


def cambiar_humo(ruta, prendido):
    """Prende o apaga el humo de las fogatas (opciones de partículas de Embeddium Extra)."""
    if not os.path.exists(ruta):
        return
    with open(ruta, encoding="utf-8") as f:
        opciones = json.load(f)
    otras = opciones.setdefault("particle_settings", {}).setdefault("other", {})
    for humo in ("campfire_cosy_smoke", "campfire_signal_smoke"):
        otras["minecraft:" + humo] = prendido
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(opciones, f, indent=2)


def aplicar_graficos(mc, nivel):
    g = GRAFICOS[nivel]
    cambiar_options(mc, {**g["options"], **tecla_minimapa(mc)})
    config = os.path.join(mc, "config")
    reemplazar_en(os.path.join(config, "embeddium-options.json"),
                  r'("leaves_quality":\s*)"\w+"', rf'\g<1>"{g["hojas"]}"')
    reemplazar_en(os.path.join(config, "sodiumdynamiclights-client.toml"),
                  r'^(\s*mode\s*=\s*)"\w+"', rf'\g<1>"{g["luces"]}"')
    if g["shaders"] is False:
        reemplazar_en(os.path.join(config, "oculus.properties"),
                      r'^enableShaders=\w+', "enableShaders=false")
    cambiar_humo(os.path.join(config, "sodium-extra-options.json"), g["humo"])
    for perfil in glob.glob(os.path.join(config, "xaero", "minimap", "profiles", "*.cfg")):
        reemplazar_en(perfil, r'^display_minimap = \w+', f"display_minimap = {str(g['minimapa']).lower()}")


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


ANCHO, ALTO = 760, 698  # tamaño base: todo se dibuja en estas medidas y se agranda con la ventana
AMARILLO, VERDE, BLANCO = "#ffff55", "#55ff55", "white"
COLORES_LISTA = {"Instalado": VERDE, "Actualizado": "#55ffff", "Borrado": "#ff7777", "Falta": AMARILLO}


class Ventana:
    def __init__(self, cfg, audio):
        self.cfg, self.audio = cfg, audio
        self.vista = "inicio"  # inicio, graficos, trabajando o fin
        self.mensaje, self.color = "", AMARILLO
        self.cambios = []  # [(tipo, nombre)] de la última actualización
        self.cola = queue.Queue()  # lo que el hilo de trabajo le pide a la ventana
        self.tam_fondo = self.fondo = self.pendiente = None

        self.raiz = tk.Tk()
        self.raiz.title(NOMBRE)
        self.raiz.minsize(ANCHO * 3 // 4, ALTO * 3 // 4)
        self.icono = tk.PhotoImage(data=ICONO_PNG)
        self.raiz.iconphoto(True, self.icono)
        x = (self.raiz.winfo_screenwidth() - ANCHO) // 2
        y = (self.raiz.winfo_screenheight() - ALTO) // 2
        self.raiz.geometry(f"{ANCHO}x{ALTO}+{x}+{max(y, 0)}")  # centrada en la pantalla
        self.lienzo = tk.Canvas(self.raiz, highlightthickness=0, bd=0, bg="#101010")
        self.lienzo.pack(fill="both", expand=True)
        if Image:
            self.original = Image.open(io.BytesIO(base64.b64decode(recursos.FONDO_PNG))).convert("RGB")

        # lista de lo instalado, con barra para deslizar
        self.panel = tk.Frame(self.lienzo, bg="#000000", bd=0)
        barra = tk.Scrollbar(self.panel)
        barra.pack(side="right", fill="y")
        self.lista = tk.Text(self.panel, bg="#1b1b1b", fg=BLANCO, bd=0, padx=10, pady=8, wrap="none",
                             cursor="arrow", state="disabled", yscrollcommand=barra.set)
        self.lista.pack(side="left", fill="both", expand=True, padx=2, pady=2)
        barra.config(command=self.lista.yview)
        for tipo, color in COLORES_LISTA.items():
            self.lista.tag_config(tipo, foreground=color)

        self.lienzo.bind("<Configure>", self.al_cambiar_tamano)
        self.raiz.bind("<F11>", lambda _: self.pantalla_completa())
        self.raiz.bind("<Escape>", lambda _: self.raiz.attributes("-fullscreen", False))
        self.raiz.protocol("WM_DELETE_WINDOW", self.cerrar)
        audio.musica(cfg["musica"])
        self.atender_cola()

    # ---------- dibujo ----------
    def al_cambiar_tamano(self, _):
        if self.pendiente:
            self.raiz.after_cancel(self.pendiente)
        self.pendiente = self.raiz.after(40, self.dibujar)

    def preparar_fondo(self, w, h):
        """Fondo centrado y agrandado; a los costados, el mismo fondo borroso y oscuro."""
        if self.tam_fondo == (w, h):
            return
        self.tam_fondo = (w, h)
        if not Image or (w, h) == (ANCHO, ALTO):
            self.fondo = tk.PhotoImage(data=recursos.FONDO_PNG)
            return
        lleno = max(w / ANCHO, h / ALTO)
        chico = self.original.resize((ANCHO // 4, ALTO // 4)).filter(ImageFilter.GaussianBlur(6))
        imagen = chico.resize((int(ANCHO * lleno) + 1, int(ALTO * lleno) + 1))
        izq, arr = (imagen.width - w) // 2, (imagen.height - h) // 2
        imagen = ImageEnhance.Brightness(imagen.crop((izq, arr, izq + w, arr + h))).enhance(0.45)
        centro = self.original.resize((round(ANCHO * self.s), round(ALTO * self.s)), Image.LANCZOS)
        imagen.paste(centro, ((w - centro.width) // 2, (h - centro.height) // 2))
        datos = io.BytesIO()
        imagen.save(datos, "PNG", compress_level=1)
        self.fondo = tk.PhotoImage(data=base64.b64encode(datos.getvalue()))

    def pos(self, x, y):
        return self.x0 + x * self.s, self.y0 + y * self.s

    def texto(self, x, y, contenido, tam, color, ancho_max=None, tag=""):
        """Texto con sombra, estilo Minecraft. Devuelve el id del texto de adelante."""
        cx, cy = self.pos(x, y)
        opciones = dict(text=contenido, font=("Monocraft", max(6, round(tam * self.s))), justify="center",
                        width=ancho_max * self.s if ancho_max else 0, tags=tag)
        d = 2 * self.s
        self.lienzo.create_text(cx + d, cy + d, fill="#3f3f3f", **opciones)
        return self.lienzo.create_text(cx, cy, fill=color, **opciones)

    def boton(self, x, y, contenido, accion, w=280, h=46, tam=13, activo=True, marcado=False):
        c, tag = self.lienzo, f"boton_{x}_{y}"
        (ax, ay), (bx, by), b = self.pos(x - w / 2, y - h / 2), self.pos(x + w / 2, y + h / 2), 2 * self.s
        relleno, borde = ("#6f6f6f", "#a8a8a8") if activo else ("#3c3c3c", "#555555")
        if marcado:
            borde = VERDE
        c.create_rectangle(ax, ay, bx, by, fill="#000000", outline="", tags=tag)
        cara = c.create_rectangle(ax + b, ay + b, bx - b, by - b, fill=relleno, outline=borde,
                                  width=b, tags=tag)
        self.texto(x, y, contenido, tam, BLANCO if activo else "#8a8a8a", tag=tag)
        if not activo:
            return

        def entrar(_):
            c.itemconfig(cara, fill="#7e8bc0", outline="#c6cdf0")
            c.config(cursor="hand2")

        def salir(_):
            c.itemconfig(cara, fill=relleno, outline=borde)
            c.config(cursor="")

        def clic(_):
            self.audio.clic()
            accion()

        c.tag_bind(tag, "<Enter>", entrar)
        c.tag_bind(tag, "<Leave>", salir)
        c.tag_bind(tag, "<ButtonRelease-1>", clic)

    def dibujar(self):
        self.pendiente = None
        w, h = self.lienzo.winfo_width(), self.lienzo.winfo_height()
        self.s = min(w / ANCHO, h / ALTO)
        self.x0, self.y0 = (w - ANCHO * self.s) / 2, (h - ALTO * self.s) / 2
        self.preparar_fondo(w, h)
        self.lienzo.delete("all")
        self.lienzo.config(cursor="")
        self.lienzo.create_image(w // 2, h // 2, image=self.fondo)

        izq, der, medio = ANCHO // 2 - 150, ANCHO // 2 + 150, ANCHO // 2
        self.boton(105, 20, "Pantalla completa", self.pantalla_completa, w=195, h=30, tam=10)
        self.boton(ANCHO - 90, 20, "Música: Sí" if self.cfg["musica"] else "Música: No",
                   self.alternar_musica, w=165, h=30, tam=10)

        if self.cambios and self.vista in ("trabajando", "fin"):
            self.lista.config(font=("Monocraft", max(6, round(10 * self.s))))
            self.lienzo.create_window(*self.pos(medio, 318), window=self.panel,
                                      width=660 * self.s, height=300 * self.s)
        if self.vista == "graficos":
            self.texto(medio, 490, "Gráficos", 16, BLANCO)
            self.texto(medio, 532, self.mensaje or "Potato: más FPS.  Medio: recomendado.  Altos: más lindo.",
                       11, self.color if self.mensaje else "#d0d0d0", ANCHO - 60)
            for i, nivel in enumerate(GRAFICOS):
                self.boton(medio + (i - 1) * 205, 585, nivel, lambda n=nivel: self.cambiar_graficos(n),
                           w=190, marcado=self.cfg.get("graficos") == nivel)
            self.boton(medio, 645, "Volver atrás", self.volver)
            return
        self.texto(medio, 490, "Carpeta de mods", 14, BLANCO)
        self.texto(medio, 515, self.cfg["mods"], 10, "#d0d0d0", ANCHO - 60)
        self.dibujar_estado()
        if self.vista == "fin":
            self.boton(izq, 640, "Volver atrás", self.volver)
            self.boton(der, 640, "Cerrar", lambda: self.raiz.after(250, self.cerrar))
        else:
            libre = self.vista == "inicio"
            self.boton(izq, 598, "Cambiar carpeta", self.cambiar_carpeta, activo=libre)
            self.boton(der, 598, "Actualizar", self.actualizar, activo=libre)
            self.boton(izq, 652, "Cambiar teclas", self.cambiar_teclas, activo=libre)
            self.boton(der, 652, "Gráficos", self.abrir_graficos, activo=libre)

    def dibujar_estado(self):
        self.lienzo.delete("estado")
        self.texto(ANCHO // 2, 550, self.mensaje, 12, self.color, ANCHO - 60, tag="estado")

    def ir(self, vista, mensaje="", color=AMARILLO):
        self.vista, self.mensaje, self.color = vista, mensaje, color
        self.dibujar()

    # ---------- botones ----------
    @property
    def mc(self):
        return os.path.dirname(self.cfg["mods"])

    def pantalla_completa(self):
        self.raiz.attributes("-fullscreen", not self.raiz.attributes("-fullscreen"))

    def alternar_musica(self):
        self.cfg["musica"] = not self.cfg["musica"]
        guardar_config(self.cfg)
        self.audio.musica(self.cfg["musica"])
        self.dibujar()

    def cambiar_carpeta(self):
        elegida = filedialog.askdirectory(title="Elegí la carpeta mods", initialdir=self.cfg["mods"])
        if not elegida:
            return
        elegida = os.path.normpath(elegida)
        if os.path.basename(elegida).lower() != "mods":  # eligió la carpeta del juego
            elegida = os.path.join(elegida, "mods")
        self.cfg["mods"] = elegida
        guardar_config(self.cfg)
        self.ir("inicio")

    def volver(self):
        self.ir("inicio")

    def abrir_graficos(self):
        self.ir("graficos")

    def cambiar_teclas(self):
        if not messagebox.askyesno(NOMBRE, "Se cambian tus teclas por las del modpack.\n"
                                           "Cerrá Minecraft antes de seguir.\n\n¿Cambiarlas?"):
            return
        try:
            n = aplicar_teclas(self.mc)
            self.ir("inicio", f"Listo, teclas cambiadas: {n}" if n else "Ya tenías las teclas del modpack", VERDE)
        except Aviso as e:
            messagebox.showwarning(NOMBRE, str(e))
        except OSError as e:
            messagebox.showerror(NOMBRE, f"No se pudieron cambiar las teclas.\n\nDetalle: {e}")

    def cambiar_graficos(self, nivel):
        try:
            aplicar_graficos(self.mc, nivel)
        except Aviso as e:
            messagebox.showwarning(NOMBRE, str(e))
            return
        except OSError as e:
            messagebox.showerror(NOMBRE, f"No se pudieron cambiar los gráficos.\n\nDetalle: {e}")
            return
        self.cfg["graficos"] = nivel
        guardar_config(self.cfg)
        self.ir("graficos", f"Gráficos en {nivel}. Se ven al abrir Minecraft.", VERDE)

    def cerrar(self):
        self.audio.cerrar()
        self.raiz.destroy()

    # ---------- actualizar ----------
    def actualizar(self):
        if minecraft_abierto(self.mc):
            messagebox.showwarning(NOMBRE, MINECRAFT_ABIERTO)
            return
        guardar_config(self.cfg)
        self.cambios = []
        self.lista.config(state="normal")
        self.lista.delete("1.0", "end")
        self.lista.config(state="disabled")
        self.ir("trabajando", "Buscando actualizaciones...")
        threading.Thread(target=self.trabajo, daemon=True).start()

    def en_ventana(self, funcion, *args):
        """Ejecuta algo en el hilo de la ventana (tkinter no se puede tocar desde otro hilo)."""
        self.cola.put((funcion, args))

    def atender_cola(self):
        while not self.cola.empty():
            funcion, args = self.cola.get()
            funcion(*args)
            if funcion == self.cerrar:
                return
        self.raiz.after(30, self.atender_cola)

    def estado(self, contenido):
        def poner():
            self.mensaje = contenido
            self.dibujar_estado()
        self.en_ventana(poner)

    def registrar(self, tipo, nombre):
        """Agrega un renglón a la lista de lo instalado."""
        def agregar():
            self.cambios.append((tipo, nombre))
            al_final = self.lista.yview()[1] >= 0.999  # si subió a mirar algo, no lo mueve
            self.lista.config(state="normal")
            self.lista.insert("end", f"{tipo:<12}", tipo)
            self.lista.insert("end", nombre + "\n")
            self.lista.config(state="disabled")
            if al_final:
                self.lista.see("end")
            if len(self.cambios) == 1:
                self.dibujar()  # aparece la lista
        self.en_ventana(agregar)

    def preguntar(self, mensaje):
        """Muestra una pregunta Sí/No desde el hilo de trabajo y espera la respuesta."""
        respuesta, listo = {}, threading.Event()

        def mostrar():
            respuesta["si"] = messagebox.askyesno(NOMBRE, mensaje, icon="warning")
            listo.set()

        self.en_ventana(mostrar)
        listo.wait()
        return respuesta["si"]

    def fallo(self, mensaje):
        self.ir("inicio")
        messagebox.showerror(NOMBRE, mensaje)

    def trabajo(self):
        cfg, mc = self.cfg, self.mc
        try:
            archivos = listar()
            if auto_actualizar(archivos):
                self.en_ventana(self.cerrar)
                return
            ajenos = mods_ajenos(archivos, cfg["mods"], cfg.get("instalados", []))
            if ajenos and not self.preguntar(
                    f"La carpeta tiene mods, ¿proseguir?\n\n"
                    f"Hay {len(ajenos)} mod(s) que no son del modpack. "
                    f"Si seguís, se mandan a la papelera."):
                self.en_ventana(self.ir, "inicio", "Cancelado, no se tocó nada", BLANCO)
                return
            sincronizar(archivos, cfg["mods"], self.estado, self.registrar, cfg.setdefault("enlaces", {}))
            sincronizar_carpetas(archivos, mc, self.estado, self.registrar)
            cfg["instalados"] = sorted(mods_del_repo(archivos))
            guardar_config(cfg)
            fecha = fecha_version()
            self.estado("Buscando Java")
            java = buscar_java(mc)
            forge, error_forge = False, None
            try:
                forge = bool(java) and instalar_forge(mc, self.estado, java)
            except (requests.ConnectionError, requests.Timeout):
                error_forge = "No se pudo descargar Forge. Revisá tu conexión y volvé a tocar Actualizar."
            except Exception as e:
                error_forge = f"Error de MC Autoupdate al instalar Forge, contacte con Gonza.\n\nDetalle: {e}"
            self.en_ventana(self.terminado, fecha, forge, error_forge, bool(java))
        except (requests.ConnectionError, requests.Timeout):
            self.en_ventana(self.fallo, "No se pudo conectar a internet. Revisá tu conexión y probá de nuevo.")
        except PermissionError:  # Windows no deja cambiar un archivo que se está usando
            self.en_ventana(self.fallo, MINECRAFT_ABIERTO)
        except Exception as e:
            # repo sin commit, lista.json faltante o rota, archivo que no está en GitHub, etc.
            self.en_ventana(self.fallo, f"Error de MC Autoupdate, contacte con Gonza.\n\nDetalle: {e}")

    def terminado(self, fecha, forge, error_forge, hay_java):
        faltan = sum(tipo == "Falta" for tipo, _ in self.cambios)
        if faltan:
            self.ir("fin", f"Faltan {faltan} archivo(s) que GitHub todavía no publicó. "
                           f"Tocá Actualizar de nuevo en 5 minutos.", AMARILLO)
        elif self.cambios or forge:
            texto = f"Se actualizó a la versión {fecha}" if fecha else "Instalado correctamente"
            self.ir("fin", texto + (", Forge incluido" if forge else ""), VERDE)
        else:
            self.ir("fin", "No se actualizó, ya tenés la última versión" + (f" ({fecha})" if fecha else ""),
                    BLANCO)
        if forge:
            messagebox.showinfo(NOMBRE, "Forge 1.20.1 quedó instalado.\n\nEn el launcher elegí el "
                                        "perfil \"forge\" para jugar. Si el launcher estaba abierto, "
                                        "cerralo y abrilo de nuevo.")
        if error_forge:
            messagebox.showerror(NOMBRE, error_forge)
        if not hay_java and messagebox.askyesno(
                NOMBRE, f"No se encontró Java {JAVA_MINIMO} o más nuevo, y hace falta para jugar con Forge.\n\n"
                        f"Instalalo y volvé a tocar Actualizar.\n\n¿Abrir la página para descargarlo?",
                icon="warning"):
            webbrowser.open(JAVA_WEB)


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
    cfg.setdefault("mods", MODS_POR_DEFECTO)
    audio = Audio()
    cargar_fuente()
    Ventana(cfg, audio).raiz.mainloop()


if __name__ == "__main__":
    main()
