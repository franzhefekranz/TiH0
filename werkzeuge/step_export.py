#!/usr/bin/env python3
"""STEP-Export der TiH0-Modelle ohne FreeCAD (OpenCascade ueber cadquery-ocp).

Jedes Laserteil wird als Volumenkoerper in seiner Einbaulage exportiert, mit
Teilenamen und Farbe (XCAF). Teile ohne ebene Lage kommen flach neben das Modell.

    pip install cadquery-ocp
    python3 werkzeuge/step_export.py                    # alle Modelle, 1,5 mm
    python3 werkzeuge/step_export.py --t 3 Seilbahn     # einzelne Modelle, 3 mm

Ausgabe: ausgabe_<t>mm/<Modell>/<Modell>.step
"""
import argparse, contextlib, io, math, os, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(REPO, "generator"))

from OCP.gp import gp_Pnt, gp_Vec, gp_Trsf, gp_GTrsf, gp_Mat, gp_XYZ, gp_Ax2, gp_Dir
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace,
                                BRepBuilderAPI_Transform, BRepBuilderAPI_GTransform)
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism, BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeCone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.IFSelect import IFSelect_RetDone

FARBEN = {"holz": (0.82, 0.69, 0.50), "metall": (0.6, 0.6, 0.65), "seil": (0.2, 0.2, 0.2),
          "glas": (0.7, 0.85, 0.95), "messing": (0.8, 0.65, 0.3), "kunststoff": (0.2, 0.2, 0.2)}


def _wire(coords):
    mp = BRepBuilderAPI_MakePolygon()
    pts = list(coords)
    if pts[0] == pts[-1]: pts = pts[:-1]
    for x, y in pts: mp.Add(gp_Pnt(float(x), float(y), 0.0))
    mp.Close()
    return mp.Wire()


def prisma(geom, dicke):
    """shapely-Flaeche mit Loechern -> Prisma in +z (dicke > 0), lokal."""
    teile = []
    geom = geom.buffer(0)
    for g in getattr(geom, "geoms", [geom]):
        if g.is_empty or g.geom_type != "Polygon": continue
        g = g.simplify(0.03, preserve_topology=True)
        if g.is_empty or g.area < 1e-4: continue
        g = g.__class__(g.exterior.coords, [i.coords for i in g.interiors])
        from shapely.geometry.polygon import orient
        g = orient(g, 1.0)
        mf = BRepBuilderAPI_MakeFace(_wire(g.exterior.coords))
        for i in g.interiors:
            if len(i.coords) > 3: mf.Add(_wire(i.coords))
        if not mf.IsDone(): continue
        teile.append(BRepPrimAPI_MakePrism(mf.Face(), gp_Vec(0, 0, dicke)).Shape())
    if not teile: return None
    if len(teile) == 1: return teile[0]
    c = TopoDS_Compound(); b = BRep_Builder(); b.MakeCompound(c)
    for s in teile: b.Add(c, s)
    return c


def _affin(f, b):
    p0, px, py = f(0, 0), f(1, 0), f(0, 1)
    ex = [px[i] - p0[i] for i in range(3)]; ey = [py[i] - p0[i] for i in range(3)]
    for x, y in ((b[0], b[1]), (b[2], b[3]), (b[0], b[3]), (b[2], b[1]), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)):
        q = f(x, y); r = [p0[i] + x * ex[i] + y * ey[i] for i in range(3)]
        if max(abs(q[i] - r[i]) for i in range(3)) > 1e-4: return None
    return p0, ex, ey


def _transform(s, p0, ex, ey, ez):
    dot = lambda a, c: sum(a[i] * c[i] for i in range(3))
    fast = (abs(dot(ex, ex) - 1) < 0.02 and abs(dot(ey, ey) - 1) < 0.02 and abs(dot(ex, ey)) < 0.02)
    if fast:                                         # kleine Scherung (schraege Pfeilerseiten): orthonormieren,
        lx = math.sqrt(dot(ex, ex)); ex = [c / lx for c in ex]          # Abweichung < 1 %, spart NURBS
        ey = [ey[i] - dot(ey, ex) * ex[i] for i in range(3)]; ly = math.sqrt(dot(ey, ey)); ey = [c / ly for c in ey]
        ez = [ex[1] * ey[2] - ex[2] * ey[1], ex[2] * ey[0] - ex[0] * ey[2], ex[0] * ey[1] - ex[1] * ey[0]]
        tr = gp_Trsf()
        tr.SetValues(ex[0], ey[0], ez[0], p0[0], ex[1], ey[1], ez[1], p0[1], ex[2], ey[2], ez[2], p0[2])
        return BRepBuilderAPI_Transform(s, tr, True).Shape()
    g = gp_GTrsf()
    g.SetVectorialPart(gp_Mat(ex[0], ey[0], ez[0], ex[1], ey[1], ez[1], ex[2], ey[2], ez[2]))
    g.SetTranslationPart(gp_XYZ(*p0))
    return BRepBuilderAPI_GTransform(s, g, True).Shape()


def teil_form(t, T):
    if t.pose is None: return None
    b = t.outer.bounds
    aff = _affin(t.pose, b)
    if aff is None: return None
    p0, ex, ey = aff
    ez = [ex[1] * ey[2] - ex[2] * ey[1], ex[2] * ey[0] - ex[0] * ey[2], ex[0] * ey[1] - ex[1] * ey[0]]
    nz = math.sqrt(sum(c * c for c in ez)) or 1.0
    ez = [c / nz for c in ez]
    geom = t.outer
    for h in t.holes: geom = geom.difference(h)
    if t.aussen is not None:
        a = tuple(t.aussen) + ((0.0,) if len(t.aussen) == 2 else ())
        d = sum(ez[i] * a[i] for i in range(3))
        dicke = T if a[2] > 0.3 else -T
        if d < 0: dicke = -dicke
        z0 = 0.0
    else:
        dicke, z0 = T, -T / 2
    lo = (-abs(dicke) if dicke < 0 else 0.0) + z0
    s = prisma(geom, abs(dicke))
    if s is None: return None
    if lo:
        tr = gp_Trsf(); tr.SetTranslation(gp_Vec(0, 0, lo)); s = BRepBuilderAPI_Transform(s, tr, True).Shape()
    return _transform(s, p0, ex, ey, ez)


def zubehoer_form(t, material):
    if getattr(t, "quader", None):
        x0, y0, z0, dx, dy, dz = t.quader
        return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), dx, dy, dz).Shape()
    if getattr(t, "zyl", None):
        cx, cy, z0, r1, r2, h = t.zyl
        ax = gp_Ax2(gp_Pnt(cx, cy, z0), gp_Dir(0, 0, 1))
        mk = lambda a, c: (BRepPrimAPI_MakeCone(ax, a, c, h).Shape() if abs(a - c) > 1e-6
                           else BRepPrimAPI_MakeCylinder(ax, a, h).Shape())
        return BRepAlgoAPI_Cut(mk(r1, r2), mk(max(r1 - material, 0.5), max(r2 - material, 0.5))).Shape()
    if getattr(t, "rolle", None):
        P0, P1, r = t.rolle
        v = [P1[i] - P0[i] for i in range(3)]; L = math.sqrt(sum(c * c for c in v))
        if L < 1e-6: return None
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*P0), gp_Dir(*v)), r, L).Shape()
    if t.mat == "seil" and t.pose:
        b = t.outer.bounds
        P0, P1 = t.pose(0, 0), t.pose(b[2], 0)
        v = [P1[i] - P0[i] for i in range(3)]; L = math.sqrt(sum(c * c for c in v))
        if L < 1e-6: return None
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*P0), gp_Dir(*v)), 0.25, L).Shape()
    return None


def exportiere(M, h0lib, modell, ziel):
    with contextlib.redirect_stdout(io.StringIO()):
        teile = M.aufbauen(modell)
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.ShapeFix import ShapeFix_Shape
    def add(shape, name, mat):
        if not BRepCheck_Analyzer(shape).IsValid():
            fx = ShapeFix_Shape(shape); fx.Perform(); shape = fx.Shape()
            if not BRepCheck_Analyzer(shape).IsValid(): print(f"  ! Geometrie pruefen: {name}")
        lab = st.AddShape(shape, False)
        TDataStd_Name.Set_s(lab, TCollection_ExtendedString(name))
        r, g, b = FARBEN.get(mat, FARBEN["holz"])
        ct.SetColor(lab, Quantity_Color(r, g, b, Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
    n, flach, xmax = 0, [], 0.0
    for t in teile:
        try:
            if getattr(t, "nur3d", False):
                s = zubehoer_form(t, h0lib.T)
                if s is not None: add(s, t.name, t.mat)
                continue
            s = teil_form(t, h0lib.dicke(t))
        except Exception as e:                      # einzelnes kaputtes Teil nicht zum Abbruch machen
            print(f"  ! {t.name}: {e}"); continue
        if s is None:
            flach.append(t); continue
        add(s, t.name, t.mat); n += 1
        if t.pose:
            b = t.outer.bounds
            xmax = max(xmax, *(t.pose(x, y)[0] for x, y in ((b[0], b[1]), (b[2], b[3]), (b[0], b[3]), (b[2], b[1]))))
    x0 = xmax + 30; x, y, zeile = x0, 0.0, 0.0
    for t in flach:                                  # flach neben das Modell legen
        geom = t.outer
        for h in t.holes: geom = geom.difference(h)
        b = geom.bounds; w, h_ = b[2] - b[0], b[3] - b[1]
        if x + w > x0 + 400: x, y, zeile = x0, y + zeile + 5, 0.0
        s = prisma(geom, h0lib.dicke(t))
        if s is None: continue
        tr = gp_Trsf(); tr.SetTranslation(gp_Vec(x - b[0], y - b[1], 0))
        add(BRepBuilderAPI_Transform(s, tr, True).Shape(), t.name + " (flach)", "holz")
        x += w + 5; zeile = max(zeile, h_)
    Interface_Static.SetCVal_s("write.step.schema", "AP214IS")
    Interface_Static.SetCVal_s("write.step.unit", "MM")
    w = STEPCAFControl_Writer(); w.SetNameMode(True); w.SetColorMode(True)
    w.Transfer(doc, STEPControl_AsIs)
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    ok = w.Write(ziel) == IFSelect_RetDone
    print(f"{modell}: {n} Teile in Einbaulage, {len(flach)} flach -> {ziel}" + ("" if ok else "  FEHLER"))
    return ok


def _leise():
    try:
        from OCP.Message import Message
        ms = Message.DefaultMessenger_s()
        for p in list(ms.Printers()): ms.RemovePrinter(p)
    except Exception:
        pass


def main():
    _leise()
    ap = argparse.ArgumentParser()
    ap.add_argument("modelle", nargs="*")
    ap.add_argument("--t", type=float, default=1.5)
    ap.add_argument("--massstab", type=float, default=87)
    ap.add_argument("--ordner", default=None)
    a = ap.parse_args()
    import h0lib
    h0lib.T = a.t; h0lib.M = a.massstab
    h0lib.KERF = 0.10 if a.t <= 2 else 0.15
    h0lib.FINGER = 8.0 if a.t <= 2 else 10.0
    import h0_modelle as M
    M.T = h0lib.T
    ordner = a.ordner or os.path.join(REPO, f"ausgabe_{a.t:g}mm")
    for m in (a.modelle or list(M.MODELLE)):
        exportiere(M, h0lib, m, os.path.join(ordner, m, f"{m}.step"))


if __name__ == "__main__":
    main()
