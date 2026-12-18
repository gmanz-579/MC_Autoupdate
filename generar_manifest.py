# Corré esto cada vez que agregues, edites o borres mods (o cambies el sincronizador).
# Genera manifest.json con la huella (hash) de cada mod. Después subís todo a GitHub.
import hashlib, json, os

BASE_URL = "https://raw.githubusercontent.com/gmanz-579/MC_Autoupdate/main"
CARPETA_MODS = "mods"

MANIFEST = {
    "sincronizador_version": "1.0.0",   # subila cuando cambies el sincronizador
    "sincronizador_url": f"{BASE_URL}/sincronizador.exe",
    "mods": [],
}

def sha1(ruta):
    h = hashlib.sha1()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()

for nombre in sorted(os.listdir(CARPETA_MODS)):
    if nombre.endswith(".jar"):
        MANIFEST["mods"].append({
            "file": nombre,
            "sha1": sha1(os.path.join(CARPETA_MODS, nombre)),
            "url": f"{BASE_URL}/{CARPETA_MODS}/{nombre}",
        })

with open("manifest.json", "w", encoding="utf-8") as f:
    json.dump(MANIFEST, f, indent=2)

print(f"manifest.json generado con {len(MANIFEST['mods'])} mods")
