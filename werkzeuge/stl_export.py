#!/usr/bin/env python3
# TiH0 - Laserschnitt-Modelle in H0
# Copyright (c) 2026 Taxis Instruments
"""STL-Dateien fuer den 3D-Druck (OpenCascade ueber cadquery-ocp, ohne FreeCAD).

Jedes Teil wird flach liegend als Platte in seiner Materialstaerke ausgegeben, mit allen Zinken, Zapfen,
Fenstern und Bohrungen wie beim Lasersatz. Gleiche Teile kommen nur einmal als Datei (mit Stueckzahl im Namen).
Zusaetzlich werden alle Teile eines Modells auf fertige Druckplatten fuer das Druckbett verteilt.

    pip install cadquery-ocp
    python3 werkzeuge/stl_export.py                        # alle Modelle, 1,5 mm, Bett 200 x 200 mm
    python3 werkzeuge/stl_export.py --t 3 Bahnhof Kirche   # einzelne Modelle, 3-mm-Satz
    python3 werkzeuge/stl_export.py --bett 250x210         # anderes Druckbett
    python3 werkzeuge/stl_export.py --spiel 0.15           # mehr Passungsspiel (Standard 0,1 mm je Seite)

Ausgabe: ausgabe_stl_<t>mm/<Modell>/
    <Modell>_Druckplatte_<n>.stl   alle Teile, fertig verteilt auf das Druckbett
    teile/<Teil>_x<Anzahl>.stl     jedes Teil einzeln, gleiche Teile zusammengefasst
    <Modell>_Stueckliste.txt       Teile, Anzahl, Staerke, Druckplatte
Teile, die nicht auf das Bett passen (auch nicht schraeg), werden in Stuecke geteilt; zu jeder Trennfuge gibt es
eine Lasche (gleiche Form wie die Platte an der Fuge), die man hinten ueber die Fuge klebt.
Gravuren (Fugen, Ziegel) sind nicht enthalten - dafuer gibt es die farbigen Druckvorlagen zum Bekleben.
"""
import argparse, contextlib, io, math, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "generator"))
sys.path.insert(0, HIER)

from shapely.geometry import box, Polygon, MultiPolygon
from shapely import affinity
from shapely.ops import unary_union

RAND, ABST = 3.0, 3.0                 # Abstand zum Bettrand, Abstand zwischen Teilen (mm)
LASCHE = 16.0                         # Breite der Laschen an Trennfugen (mm)


def dateiname(s):
    s = s.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    s = s.replace("Ä", "Ae").replace("Ö", "Oe").replace("Ü", "Ue")
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_")


def flaeche(t, spiel):
    g = t.outer
    for h in t.holes: g = g.difference(h)
    g = g.buffer(0)
    if spiel > 0:                     # Kontur etwas kleiner, Loecher und Schlitze etwas groesser
        g = g.buffer(-spiel, join_style=2, mitre_limit=3)
    return g.buffer(0)


def schluessel(g, d):
    """Vergleichswert fuer gleiche Teile (Lage und Drehung in 90-Grad-Schritten egal)."""
    best = None
    for w in (0, 90, 180, 270):
        h = affinity.rotate(g, w, origin=(0, 0))
        x0, y0, _, _ = h.bounds
        h = affinity.translate(h, -x0, -y0).normalize()
        ps = list(getattr(h, "geoms", [h]))
        k = (round(d, 2), round(h.area, 1), len(ps),
             tuple(tuple(round(c, 1) for c in pt) for p in ps for pt in p.exterior.coords),
             sum(len(p.interiors) for p in ps))
        if best is None or k < best: best = k
    return best


def passend(g, bw, bh):
    """g so drehen, dass es aufs Bett passt; sonst None. Rueckgabe: gedrehte Flaeche am Ursprung."""
    kand = [0.0]
    mr = g.minimum_rotated_rectangle
    if mr.geom_type == "Polygon":
        c = list(mr.exterior.coords)
        kand.append(-math.degrees(math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0])))
    for w in kand:
        h = affinity.rotate(g, w, origin="centroid")
        x0, y0, x1, y1 = h.bounds
        for dreh in (0, 90):
            hh = affinity.rotate(h, dreh, origin="centroid") if dreh else h
            x0, y0, x1, y1 = hh.bounds
            if x1 - x0 <= bw and y1 - y0 <= bh:
                return affinity.translate(hh, -x0, -y0)
    for w in range(5, 90, 5):         # schraeg aufs Bett legen
        h = affinity.rotate(g, w, origin="centroid")
        x0, y0, x1, y1 = h.bounds
        if x1 - x0 <= bw and y1 - y0 <= bh:
            return affinity.translate(h, -x0, -y0)
    return None


def teilen(name, g, bw, bh):
    """Zu grosse Teile in Stuecke mit Laschen teilen: [(name, flaeche)]."""
    mr = g.minimum_rotated_rectangle
    c = list(mr.exterior.coords)
    w = -math.degrees(math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0]))
    h = affinity.rotate(g, w, origin="centroid")
    x0, y0, x1, y1 = h.bounds
    if y1 - y0 > x1 - x0:
        h = affinity.rotate(h, 90, origin="centroid"); x0, y0, x1, y1 = h.bounds
    L = x1 - x0
    n = max(2, math.ceil(L / (min(bw, bh) - 2)))
    if y1 - y0 > max(bw, bh):         # auch quer zu gross: erst laengs teilen
        n2 = math.ceil((y1 - y0) / (min(bw, bh) - 2))
    else:
        n2 = 1
    erg = []
    sx, sy = L / n, (y1 - y0) / n2
    k = 0
    for i in range(n):
        for j in range(n2):
            st = h.intersection(box(x0 + i * sx, y0 + j * sy, x0 + (i + 1) * sx, y0 + (j + 1) * sy)).buffer(0)
            if st.area > 1: k += 1; erg.append((f"{name} Stueck {k}", st))
    lk = 0
    for i in range(1, n):
        xs = x0 + i * sx
        la = h.intersection(box(xs - LASCHE / 2, y0, xs + LASCHE / 2, y1)).buffer(-0.3, join_style=2).buffer(0)
        for j in range(n2):
            st = la.intersection(box(xs - LASCHE, y0 + j * sy + 0.5, xs + LASCHE, y0 + (j + 1) * sy - 0.5))
            if st.area > 20: lk += 1; erg.append((f"{name} Lasche {lk}", st))
    for j in range(1, n2):
        ys = y0 + j * sy
        la = h.intersection(box(x0, ys - LASCHE / 2, x1, ys + LASCHE / 2)).buffer(-0.3, join_style=2).buffer(0)
        for i in range(n):
            st = la.intersection(box(x0 + i * sx + 0.5, ys - LASCHE, x0 + (i + 1) * sx - 0.5, ys + LASCHE))
            if st.area > 20: lk += 1; erg.append((f"{name} Lasche {lk}", st))
    return erg


def verteilen(stuecke, bw, bh):
    """Teile auf moeglichst wenige Druckplatten verteilen (MaxRects, mit Drehung); ohne rectpack: Regalverfahren."""
    try:
        import rectpack
    except ImportError:
        return verteilen_regal(stuecke, bw, bh)
    E = 10                                                   # Rechnen in 0,1 mm
    pk = rectpack.newPacker(mode=rectpack.PackingMode.Offline, bin_algo=rectpack.PackingBin.BFF,
                            pack_algo=rectpack.MaxRectsBssf, sort_algo=rectpack.SORT_AREA, rotation=True)
    for i, (g, info) in enumerate(stuecke):
        w, h = g.bounds[2], g.bounds[3]
        pk.add_rect(int(math.ceil((w + ABST) * E)), int(math.ceil((h + ABST) * E)), rid=i)
    pk.add_bin(int((bw + ABST) * E), int((bh + ABST) * E), count=float("inf"))
    pk.pack()
    platten = {}
    for b, x, y, w, h, rid in pk.rect_list():
        g, info = stuecke[rid]
        gw = g.bounds[2]
        if (abs(w / E - ABST - gw) > 0.2):                 # gedreht abgelegt
            g = affinity.rotate(g, 90, origin=(0, 0))
            x0_, y0_, _, _ = g.bounds; g = affinity.translate(g, -x0_, -y0_)
        platten.setdefault(b, []).append((affinity.translate(g, x / E, y / E), info))
    if len(pk.rect_list()) != len(stuecke):
        return verteilen_regal(stuecke, bw, bh)
    return [platten[k] for k in sorted(platten)]


def verteilen_regal(stuecke, bw, bh):
    """Regalverfahren auf Druckplatten: stuecke = [(flaeche am Ursprung, info)] -> [[(flaeche, info)]]."""
    platten, platte, x, y, zh = [], [], 0.0, 0.0, 0.0
    for g, info in sorted(stuecke, key=lambda s: (-(s[0].bounds[3]), -(s[0].bounds[2]))):
        w, h = g.bounds[2], g.bounds[3]
        if h > w and h <= bw and w <= bh and (x + h <= bw):          # liegend, wenn es so in die Zeile passt
            g = affinity.translate(affinity.rotate(g, 90, origin=(0, 0)), w, 0)
            x0_, y0_, _, _ = g.bounds; g = affinity.translate(g, -x0_, -y0_)
            w, h = g.bounds[2], g.bounds[3]
        if x + w > bw:
            x, y, zh = 0.0, y + zh + ABST, 0.0
        if y + h > bh:
            platten.append(platte); platte, x, y, zh = [], 0.0, 0.0, 0.0
        platte.append((affinity.translate(g, x, y), info))
        x += w + ABST; zh = max(zh, h)
    if platte: platten.append(platte)
    return platten


def schreibe_stl(formen, pfad):
    """formen = [(shapely-Flaeche, dicke)] -> binaere STL."""
    from step_export import prisma
    from OCP.TopoDS import TopoDS_Compound
    from OCP.BRep import BRep_Builder
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.StlAPI import StlAPI_Writer
    c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c)
    n = 0
    for g, d in formen:
        s = prisma(g, d)
        if s is not None: b.Add(c, s); n += 1
    if not n: return False
    BRepMesh_IncrementalMesh(c, 0.03, False, 0.3, True)
    w = StlAPI_Writer(); w.ASCIIMode = False
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    return w.Write(c, pfad)


def exportiere(M, h0lib, modell, ordner, bw, bh, spiel):
    with contextlib.redirect_stdout(io.StringIO()):
        teile = M.aufbauen(modell)
    gruppen = {}                       # schluessel -> [name, flaeche, dicke, anzahl]
    reihenfolge = []
    for t in teile:
        if getattr(t, "nur3d", False): continue
        d = h0lib.dicke(t)
        g = flaeche(t, spiel)
        if g.is_empty or g.area < 0.5: continue
        k = schluessel(g, d)
        if k in gruppen:
            gruppen[k][3] += 1
        else:
            gruppen[k] = [t.name, g, d, 1]; reihenfolge.append(k)
    stuecke, liste, geteilt = [], [], 0
    ziel = os.path.join(ordner, modell)
    for nr, k in enumerate(reihenfolge, 1):
        name, g, d, anz = gruppen[k]
        p = passend(g, bw, bh)
        teilstuecke = [(name, p)] if p is not None else None
        if teilstuecke is None:
            geteilt += 1
            teilstuecke = []
            for nm, st in teilen(name, g, bw, bh):
                q = passend(st, bw, bh)
                if q is None: print(f"  ! {nm} passt auch geteilt nicht aufs Bett"); continue
                teilstuecke.append((nm, q))
        for nm, q in teilstuecke:
            datei = f"{nr:03d}_{dateiname(nm)}" + (f"_x{anz}" if anz > 1 else "") + ".stl"
            schreibe_stl([(q, d)], os.path.join(ziel, "teile", datei))
            liste.append([nm, anz, d, q.bounds[2], q.bounds[3], datei, set()])
            for i in range(anz):
                stuecke.append((q, (len(liste) - 1, d)))
    platten = verteilen(stuecke, bw, bh)
    for pn, platte in enumerate(platten, 1):
        schreibe_stl([(g, info[1]) for g, info in platte], os.path.join(ziel, f"{modell}_Druckplatte_{pn}.stl"))
        for g, info in platte: liste[info[0]][6].add(pn)
    with open(os.path.join(ziel, f"{modell}_Stueckliste.txt"), "w", encoding="utf-8") as f:
        f.write(f"TiH0 - {modell} - STL fuer den 3D-Druck\n")
        f.write(f"Druckbett {bw + 2 * RAND:g} x {bh + 2 * RAND:g} mm, Passungsspiel {spiel:g} mm je Seite, "
                f"{len(platten)} Druckplatte(n)\n")
        f.write("Teile flach drucken, Oberseite = Sichtseite. Staerke 1,5 mm: 0,15-mm-Schichten, 100 % Fuellung.\n")
        f.write("'Stueck' = zu grosses Teil, geteilt; 'Lasche' hinten ueber die Trennfuge kleben.\n\n")
        f.write(f"{'Teil':46s} {'Anz':>3s} {'Staerke':>7s} {'Groesse mm':>14s}  Platte  Datei\n")
        for nm, anz, d, w, h, datei, pl in liste:
            f.write(f"{nm[:46]:46s} {anz:3d} {d:5.1f}mm {w:6.1f}x{h:6.1f}  {','.join(map(str, sorted(pl))):6s}  teile/{datei}\n")
    print(f"{modell}: {sum(l[1] for l in liste)} Teile ({len(liste)} verschiedene) auf {len(platten)} Druckplatte(n)"
          + (f", {geteilt} Teil(e) geteilt" if geteilt else ""))
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modelle", nargs="*")
    ap.add_argument("--t", type=float, default=1.5, help="Materialstaerke des Satzes (1.5 oder 3)")
    ap.add_argument("--bett", default="200x200", help="Druckbett in mm, z. B. 200x200")
    ap.add_argument("--spiel", type=float, default=0.1, help="Passungsspiel je Seite in mm (Standard 0,1)")
    ap.add_argument("--ordner", default=None)
    a = ap.parse_args()
    bx, by = (float(v) for v in a.bett.lower().split("x"))
    import h0lib, h0_modelle as M
    h0lib.T = a.t; M.T = a.t
    ordner = a.ordner or os.path.join(REPO, f"ausgabe_stl_{a.t:g}mm")
    for n in a.modelle or list(M.MODELLE):
        try:
            exportiere(M, h0lib, n, ordner, bx - 2 * RAND, by - 2 * RAND, a.spiel)
        except Exception as e:
            print(f"{n}: FEHLER {e}")


if __name__ == "__main__":
    main()
