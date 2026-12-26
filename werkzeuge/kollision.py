#!/usr/bin/env python3
"""Kollisionspruefung: welche Laserteile durchdringen sich in der Einbaulage?

Baut jedes Teil wie im STEP-Export als Volumenkoerper und berechnet paarweise das
Schnittvolumen (Vorauswahl ueber Huellquader). Gemeldet werden Paare mit mehr als
--min mm3 gemeinsamem Volumen.

    python3 werkzeuge/kollision.py [Modell ...] [--t 3] [--min 2]
"""
import argparse, contextlib, io, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "generator")); sys.path.insert(0, HIER)

from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp


def volumen(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return abs(g.Mass())


def pruefe(M, h0lib, S, modell, vmin):
    with contextlib.redirect_stdout(io.StringIO()):
        teile = M.aufbauen(modell)
    formen = []
    for t in teile:
        if getattr(t, "nur3d", False): continue
        try: s = S.teil_form(t, h0lib.dicke(t))
        except Exception: s = None
        if s is None: continue
        b = Bnd_Box(); BRepBndLib.Add_s(s, b)
        p, q = b.CornerMin(), b.CornerMax()
        formen.append((t.name, s, (p.X(), p.Y(), p.Z(), q.X(), q.Y(), q.Z())))
    treffer = []
    for i in range(len(formen)):
        ni, si, bi = formen[i]
        for j in range(i + 1, len(formen)):
            nj, sj, bj = formen[j]
            if any(bi[k] >= bj[k + 3] - 0.05 or bj[k] >= bi[k + 3] - 0.05 for k in range(3)): continue
            try:
                c = BRepAlgoAPI_Common(si, sj)
                v = volumen(c.Shape()) if c.IsDone() else 0.0
            except Exception:
                continue
            if v > vmin: treffer.append((v, ni, nj))
    treffer.sort(reverse=True)
    return treffer, len(formen)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modelle", nargs="*")
    ap.add_argument("--t", type=float, default=1.5)
    ap.add_argument("--min", type=float, default=2.0, help="Schwelle Schnittvolumen mm3")
    ap.add_argument("--max", type=int, default=12, help="hoechstens so viele Paare je Modell zeigen")
    a = ap.parse_args()
    import h0lib
    h0lib.T = a.t; h0lib.KERF = 0.10 if a.t <= 2 else 0.15; h0lib.FINGER = 8.0 if a.t <= 2 else 10.0
    import h0_modelle as M
    M.T = h0lib.T
    import step_export as S
    S._leise()
    gesamt = 0
    for m in (a.modelle or list(M.MODELLE)):
        tr, n = pruefe(M, h0lib, S, m, a.min)
        gesamt += len(tr)
        print(f"{m}: {n} Teile, {len(tr)} Ueberschneidungen", flush=True)
        for v, x, y in tr[:a.max]:
            print(f"   {v:9.1f} mm3  {x}  <->  {y}")
    print("SUMME", gesamt)
    return 1 if gesamt else 0


if __name__ == "__main__":
    sys.exit(main())
