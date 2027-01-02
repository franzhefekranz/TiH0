#!/usr/bin/env python3
"""TiH0 - alle Modelle erzeugen und Release-Pakete packen.

  python3 alles_erzeugen.py                 # alle Modelle in 1,5 und 3 mm, Detailansichten, Makros
  python3 alles_erzeugen.py --t 1.5         # nur eine Materialstaerke
  python3 alles_erzeugen.py Kirche Bahnhof  # nur einzelne Modelle
  python3 alles_erzeugen.py --paket         # zusaetzlich ZIP-/PDF-Pakete in dist/ (fuer GitHub-Releases)
  python3 alles_erzeugen.py --step          # zusaetzlich STEP-Dateien (pip install cadquery-ocp)
  python3 alles_erzeugen.py --stl           # zusaetzlich STL fuer den 3D-Druck (pip install cadquery-ocp rectpack)
  python3 alles_erzeugen.py --ohne-karton   # ohne den Karton-Faltsatz (dritte Kategorie)
  python3 alles_erzeugen.py --ohne-druck    # ohne die farbigen Druckvorlagen zum Bekleben (A4)
  python3 alles_erzeugen.py --ohne-ritzen   # Karton-Faltsatz nur mit Perforation, ohne geritzte Variante

Ergebnis: ausgabe_1.5mm/, ausgabe_3mm/, ausgabe_1.5mm_ohne_gravur/, ausgabe_3mm_ohne_gravur/ (nur Schnitte), ausgabe_karton_1.5mm/ (Faltkanten perforiert),
          ausgabe_karton_1.5mm_geritzt/ (Faltkanten als durchgehende Ritzlinie), ausgabe_druck_1.5mm/
          (farbige Druckvorlagen zum Bekleben, A4, natur und bunt), freecad_makros/,
          docs/Drehscheibe_Schaltplan_Stueckliste.pdf
          und mit --paket: dist/TiH0_Lasersatz_1.5mm.zip, dist/TiH0_Lasersatz_3mm.zip,
          dist/TiH0_Karton_Faltsatz_1.5mm.zip, dist/TiH0_Karton_Faltsatz_1.5mm_geritzt.zip,
          dist/TiH0_Druckvorlagen_A4.zip, dist/TiH0_FreeCAD_Makros.zip, dist/TiH0_3D_Uebersicht_1.5mm.pdf
"""
import argparse, glob, os, shutil, subprocess, sys, zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable

def lauf(*args):
    print("+", " ".join(args), flush=True)
    subprocess.run([PY, *args], cwd=HIER, check=True)

def zippe(ziel, dateien, basis=HIER):
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for d in dateien:
            z.write(d, os.path.relpath(d, basis))
    print("  ->", os.path.relpath(ziel, HIER), f"{os.path.getsize(ziel) / 1e6:.1f} MB")

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("modelle", nargs="*")
    a.add_argument("--t", type=float, action="append", help="Materialstaerke (mehrfach moeglich), Standard 1.5 und 3")
    a.add_argument("--paket", action="store_true", help="ZIP-/PDF-Pakete fuer ein GitHub-Release in dist/ packen")
    a.add_argument("--step", action="store_true", help="STEP-Dateien je Modell erzeugen (braucht cadquery-ocp)")
    a.add_argument("--stl", action="store_true", help="STL-Dateien fuer den 3D-Druck, Bett 200 x 200 mm (cadquery-ocp, rectpack)")
    a.add_argument("--ohne-karton", action="store_true", help="Karton-Faltsatz (Faltnetze, 1,5 mm) nicht erzeugen")
    a.add_argument("--ohne-druck", action="store_true", help="farbige Druckvorlagen zum Bekleben (A4) nicht erzeugen")
    a.add_argument("--ohne-ritzen", action="store_true", help="Karton-Faltsatz nicht zusaetzlich mit Ritzlinien erzeugen")
    a.add_argument("--nur-mit-gravur", action="store_true", help="den Lasersatz ohne Gravuren (zum Bekleben) nicht erzeugen")
    a = a.parse_args()
    staerken = a.t or [1.5, 3.0]
    for t in staerken:
        lauf("generator/h0_modelle.py", "--t", f"{t:g}", "--png", *a.modelle)
        if not a.modelle or "Seilbahn" in a.modelle: lauf("detail/seilbahn_detail.py", f"{t:g}")
        if not a.modelle or "Drehscheibe_Ringlokschuppen" in a.modelle: lauf("detail/drehscheibe_detail.py", f"{t:g}")
        if not a.modelle or "Standseilbahn" in a.modelle: lauf("detail/standseilbahn_detail.py", f"{t:g}")
        if not a.modelle or "Schiebebuehne" in a.modelle: lauf("detail/schiebebuehne_detail.py", f"{t:g}")
        fd = [m for m in ("Drehkran", "Klappbruecke", "Lokschuppen_Tore", "Kettenkarussell") if not a.modelle or m in a.modelle]
        if fd: lauf("detail/funktion_detail.py", f"{t:g}", *fd)
        if not a.nur_mit_gravur:                # gleiche Teile, nur Schnitte: zum Bekleben mit den Druckvorlagen
            lauf("generator/h0_modelle.py", "--t", f"{t:g}", "--ohne-gravur", *a.modelle)
        if a.step: lauf("werkzeuge/step_export.py", "--t", f"{t:g}", *a.modelle)
        if a.stl: lauf("werkzeuge/stl_export.py", "--t", f"{t:g}", *a.modelle)
    if not a.ohne_karton:                       # dritte Kategorie: Karton-Faltsatz
        lauf("generator/h0_modelle.py", "--karton", "--t", "1.5", *a.modelle)
        if not a.ohne_ritzen:                   # gleiche Netze, Faltkanten als durchgehende Ritzlinie
            lauf("generator/h0_modelle.py", "--karton", "--t", "1.5", "--falz", "ritzen",
                 "--ordner", "ausgabe_karton_1.5mm_geritzt", *a.modelle)
    if not a.ohne_druck:                        # farbige Aufkleber zum Bekleben, A4, Masse fuer 1,5 mm
        lauf("werkzeuge/druckvorlagen.py", "--t", "1.5", *a.modelle)
    lauf("detail/drehscheibe_schaltplan.py")
    for f in ("Drehscheibe_Schaltplan_Stueckliste.pdf", "Drehscheibe_Schaltplan.png", "Drehscheibe_Schaltplan_Stueckliste.png"):
        if os.path.exists(os.path.join(HIER, f)): shutil.move(os.path.join(HIER, f), os.path.join(HIER, "docs", f))
    lauf("freecad/makros_erzeugen.py")
    lauf("werkzeuge/bauanleitung.py")
    if not a.paket: return
    dist = os.path.join(HIER, "dist"); os.makedirs(dist, exist_ok=True)
    doku = [os.path.join(HIER, p) for p in ("README.md", "LICENSE", "LICENSE-MODELLE.md", "docs/Anleitung.txt", "docs/Drehscheibe_Schaltplan_Stueckliste.pdf", "docs/Bauanleitungen.pdf", "docs/Bauanleitungen.md")]
    for t in staerken:
        ordner = os.path.join(HIER, f"ausgabe_{t:g}mm")
        dateien = [f for f in glob.glob(os.path.join(ordner, "**", "*"), recursive=True) if os.path.isfile(f) and not f.endswith((".png", ".step"))]
        zippe(os.path.join(dist, f"TiH0_Lasersatz_{t:g}mm.zip"), dateien + doku)
        og = os.path.join(HIER, f"ausgabe_{t:g}mm_ohne_gravur")
        if os.path.isdir(og):
            dateien = [f for f in glob.glob(os.path.join(og, "**", "*"), recursive=True) if os.path.isfile(f)]
            zippe(os.path.join(dist, f"TiH0_Lasersatz_{t:g}mm_ohne_Gravur.zip"), dateien + doku)
        step = sorted(glob.glob(os.path.join(ordner, "*", "*.step")))
        if step: zippe(os.path.join(dist, f"TiH0_STEP_{t:g}mm.zip"), step + doku)
        stl = sorted(f for f in glob.glob(os.path.join(HIER, f"ausgabe_stl_{t:g}mm", "**", "*"), recursive=True) if os.path.isfile(f))
        if stl: zippe(os.path.join(dist, f"TiH0_STL_{t:g}mm.zip"), stl + doku)
    extra = [os.path.join(HIER, "docs", "Faltnetze_Untersuchung.md")] if os.path.exists(os.path.join(HIER, "docs", "Faltnetze_Untersuchung.md")) else []
    for kname, zname in (("ausgabe_karton_1.5mm", "TiH0_Karton_Faltsatz_1.5mm.zip"),
                         ("ausgabe_karton_1.5mm_geritzt", "TiH0_Karton_Faltsatz_1.5mm_geritzt.zip")):
        kordner = os.path.join(HIER, kname)
        if os.path.isdir(kordner):
            dateien = [f for f in glob.glob(os.path.join(kordner, "**", "*"), recursive=True) if os.path.isfile(f) and not f.endswith(".png")]
            zippe(os.path.join(dist, zname), dateien + doku + extra)
    makros = [f for f in glob.glob(os.path.join(HIER, "freecad_makros", "*")) if not f.endswith("weiche_cgleis.json")]
    druck = sorted(glob.glob(os.path.join(HIER, "ausgabe_druck_1.5mm", "*.pdf")))
    if druck: zippe(os.path.join(dist, "TiH0_Druckvorlagen_A4.zip"), druck + doku)
    zippe(os.path.join(dist, "TiH0_FreeCAD_Makros.zip"), makros + doku)
    try:
        import pypdf
        w = pypdf.PdfWriter()
        t = staerken[0]
        for f in sorted(glob.glob(os.path.join(HIER, f"ausgabe_{t:g}mm", "*", "*_3D.pdf"))): w.append(f)
        ziel = os.path.join(dist, f"TiH0_3D_Uebersicht_{t:g}mm.pdf"); w.write(ziel)
        print("  ->", os.path.relpath(ziel, HIER))
    except ImportError:
        print("  (pypdf fehlt - keine Uebersichts-PDF; pip install pypdf)")

if __name__ == "__main__":
    main()
