#!/usr/bin/env python3
"""Untersuchung: Wie gut lassen sich die Modelle als zusammenhaengende Karton-Faltnetze lasern,
und wie gross muesste die Platte (Arbeitsflaeche) dafuer sein?

Fuer jedes Modell werden die Faltnetze zweimal berechnet:
  1. ohne Groessenbegrenzung  -> groesstes Netz = noetige Plattengroesse fuer ungeteilte Netze
  2. mit der Arbeitsflaeche des Lasers (Standard 400 x 380 mm: grösste Platte auf dem Wabentisch des AlgoLaser DIY KIT MK2)
Ergebnis: docs/Faltnetze_Untersuchung.md

    python3 werkzeuge/faltnetz_untersuchung.py [--t 1.5] [--platte 400x380] [Modell ...]
"""
import argparse, contextlib, io, math, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "generator"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modelle", nargs="*")
    ap.add_argument("--t", type=float, default=1.5)
    ap.add_argument("--platte", default="400x380")
    a = ap.parse_args()
    import h0lib
    h0lib.T = a.t; h0lib.GERADE_KANTEN = True; h0lib.SPERRHOLZ_PLATTEN = False; h0lib.BIEGUNG = "rillen"
    W, H = (float(v) for v in a.platte.lower().split("x"))
    import h0_modelle as M, faltnetz as F
    M.T = h0lib.T
    zeilen = []
    for m in (a.modelle or list(M.MODELLE)):
        with contextlib.redirect_stdout(io.StringIO()):
            teile = M.aufbauen(m, zinken_an=False)
        h0lib.PLATTE = (1e5, 1e5)
        _, frei = F.netz_teile(m, teile, nut=False)
        h0lib.PLATTE = (W, H)
        neu, eng = F.netz_teile(m, teile, nut=False)
        lose = len([t for t in neu if "Faltnetz" not in t.name and not getattr(t, "nur3d", False)])
        zeilen.append((m, frei, eng, lose))
        print(f"{m}: {frei['netze']} Netze, groesstes {frei['groesstes'][0]:.0f} x {frei['groesstes'][1]:.0f} mm; "
              f"auf {W:g} x {H:g}: {eng['netze']} Netze", flush=True)
    def klasse(g):
        lo, hi = min(g), max(g)
        if hi == 0: return "-"
        if lo <= min(W, H) - 10 and hi <= max(W, H) - 10: return f"{W:g} x {H:g}"
        if lo <= 390 and hi <= 870: return "400 x 880 (Erweiterung)"
        if lo <= 490 and hi <= 690: return "500 x 700"
        return f"{math.ceil(hi / 50) * 50:g} x {math.ceil(lo / 50) * 50:g}"
    tot = lambda k, z: sum(r[z][k] for r in zeilen)
    md = ["# Karton-Faltnetze: Untersuchung", "",
          f"Material {a.t:g} mm, Arbeitsflaeche {W:g} x {H:g} mm (Wabentisch des AlgoLaser DIY KIT MK2; mit Erweiterung 400 x 880 mm).",
          "Erzeugt mit `werkzeuge/faltnetz_untersuchung.py`.", "",
          "## Ergebnis in Kuerze", "",
          f"- {len(zeilen)} Modelle, {tot('teile', 1)} Laserteile, davon {tot('platten', 1)} ebene Platten als Kandidaten.",
          f"- Ohne Groessengrenze haengen {tot('in_netzen', 1)} Platten in {tot('netze', 1)} Netzen zusammen "
          f"({100 * tot('in_netzen', 1) / max(1, tot('platten', 1)):.0f} % der Kandidaten).",
          f"- Auf {W:g} x {H:g} mm: {tot('netze', 2)} Netze mit {tot('in_netzen', 2)} Platten (grosse Netze werden an Faltkanten geteilt, dort Klebelaschen).",
          ""]
    passt = [r for r in zeilen if klasse(r[1]["groesstes"]) == f"{W:g} x {H:g}"]
    groesser = [r for r in zeilen if r[1]["netze"] and r not in passt]
    md += [f"- Ungeteilt auf {W:g} x {H:g} mm: {len(passt)} Modelle; groessere Platte noetig: {len(groesser)} Modelle.",
           f"- Groesstes Netz insgesamt: {max(max(r[1]['groesstes']) for r in zeilen):.0f} mm lang "
           f"({max(zeilen, key=lambda r: max(r[1]['groesstes']))[0]}).", "",
           "## Je Modell", "",
           "| Modell | Teile | Platten | in Netzen | Netze ungeteilt | groesstes Netz (mm) | noetige Platte | Netze auf " + f"{W:g}x{H:g}" + " (Platten darin) | Laschen | Einzelteile |",
           "|---|---:|---:|---:|---:|---|---|---:|---:|---:|"]
    for m, fr, en, lose in sorted(zeilen, key=lambda r: -max(r[1]["groesstes"])):
        g = fr["groesstes"]
        md.append(f"| {m} | {fr['teile']} | {fr['platten']} | {fr['in_netzen']} | {fr['netze']} | "
                  f"{g[0]:.0f} x {g[1]:.0f} | {klasse(g)} | {en['netze']} ({en['in_netzen']}) | {en['laschen']} | {lose} |")
    md += ["", "## Erlaeuterung", "",
           "- *Platten*: ebene Teile, die gefaltet werden koennen (ohne Zahnraeder, Achsen, Fensterrahmen, Tueren, Schilder, Biegeteile, 3-mm-Tragteile).",
           "- *Einzelteile*: alles, was weiterhin einzeln geschnitten wird (Rahmen, Kleinteile, Teile ohne gemeinsame Kante).",
           "- Daecher mit Ueberstand haengen nicht an den Waenden (die Kanten treffen sich nicht); sie bilden eigene Netze (beide Dachflaechen am First gefaltet).",
           "- *noetige Platte*: kleinstes uebliches Format, auf das das groesste ungeteilte Netz passt (10 mm Rand).",
           "- Auf der Laserflaeche teilt der Generator zu grosse Netze an Faltkanten; die getrennten Kanten bekommen Klebelaschen.",
           "  Platten, die so in kein Netz mehr passen, werden einzeln geschnitten (stumpf gestossen und verklebt).",
           ""]
    ziel = os.path.join(REPO, "docs", "Faltnetze_Untersuchung.md")
    open(ziel, "w").write("\n".join(md))
    print("geschrieben:", ziel)


if __name__ == "__main__":
    main()
