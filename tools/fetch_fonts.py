"""Download the typefaces this module's theme renderers draw from, from github.com/google/fonts.
Run: python tools/fetch_fonts.py
Writes to ARCADE_THEMES_FONTS (default E:/tmp/grim/fonts). All are SIL OFL 1.1 (credits.txt).
"""
import os
import urllib.request

OUT = os.environ.get("ARCADE_THEMES_FONTS", "E:/tmp/grim/fonts")
BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {
    "ManufacturingConsent-Regular.ttf": "manufacturingconsent/ManufacturingConsent-Regular.ttf",   # Grimoire callouts
    "Texturina.ttf": "texturina/Texturina%5Bopsz,wght%5D.ttf",   # Grimoire HUD face
    "Voltaire-Regular.ttf": "voltaire/Voltaire-Regular.ttf",   # Charnel HUD face
    "VT323-Regular.ttf": "vt323/VT323-Regular.ttf",   # Wasteland callouts and HUD face
    "BarlowCondensed-Medium.ttf": "barlowcondensed/BarlowCondensed-Medium.ttf",   # Decay
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, path in FONTS.items():
        dest = os.path.join(OUT, name)
        if not os.path.exists(dest):
            urllib.request.urlretrieve(BASE + path, dest)
        print(name, os.path.getsize(dest))
