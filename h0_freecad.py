# -*- coding: utf-8 -*-
"""
h0_freecad - baut die H0-Lasermodelle als 3D-Koerper in FreeCAD (0.20 / 0.21 / 1.0)
Taxis Instruments

Jedes Laserteil wird in Materialstaerke extrudiert und so platziert, wie es im
Modell zusammengebaut wird (dieselben Daten wie fuer SVG/DXF). Gravuren werden
nicht modelliert. Teile ohne feste 3D-Lage (z. B. Biegeholz-Maentel, Spanten,
Treppenstufen) landen flach in der Gruppe "Einzelteile flach".

Benoetigt im FreeCAD-Python: shapely (wird beim ersten Lauf automatisch
installiert, falls moeglich).
"""
import os, sys, math, importlib

def _hinweis(text):
    try:
        from PySide import QtGui
        QtGui.QMessageBox.information(None, "H0-Lasersatz", text)
    except Exception:
        print(text)

def _python_kandidaten():
    import shutil
    bindir = os.path.dirname(sys.executable)
    k = [os.path.join(bindir, n) for n in ("python3", "python", "python.exe")]
    k += [os.path.join(bindir, "..", "bin", n) for n in ("python3", "python")]
    k += [os.path.join(sys.prefix, "bin", n) for n in ("python3", "python")]
    for n in ("python3", "python"):
        w = shutil.which(n)
        if w: k.append(w)
    gesehen, out = set(), []
    for p in k:
        p = os.path.realpath(p)
        if os.path.isfile(p) and p not in gesehen:
            gesehen.add(p); out.append(p)
    return out

def _shapely_bereitstellen():
    try:
        import shapely  # noqa
        return True
    except ImportError:
        pass
    import FreeCAD as App, subprocess, platform
    ziel = os.path.join(App.getUserAppDataDir(), "AdditionalPythonPackages")
    os.makedirs(ziel, exist_ok=True)
    if ziel not in sys.path: sys.path.append(ziel)
    try:
        import shapely  # noqa
        return True
    except ImportError:
        pass
    # Passendes Binaerpaket fuer FreeCADs Python-Version holen - geht mit jedem pip auf dem System
    ver = f"{sys.version_info.major}{sys.version_info.minor}"
    extra = ["--only-binary=:all:", "--python-version", ver]
    if sys.platform.startswith("linux"):
        extra += ["--platform", f"manylinux2014_{platform.machine()}"]
    try:
        import numpy  # noqa  - FreeCAD bringt numpy mit, nicht doppelt installieren
        extra.append("--no-deps")
    except ImportError:
        pass
    protokoll = []
    for py in _python_kandidaten():
        cmd = [py, "-m", "pip", "install", "--disable-pip-version-check", "--upgrade", "--target", ziel] + extra + ["shapely"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            protokoll.append(f"{py}: {r.returncode}\n{r.stderr[-400:]}")
            if r.returncode != 0: continue
            importlib.invalidate_caches()
            import shapely  # noqa
            print("H0-Lasersatz: shapely installiert nach", ziel)
            return True
        except Exception as e:
            protokoll.append(f"{py}: {e}")
    print("\n".join(protokoll))
    _hinweis("Das Python-Paket 'shapely' fehlt und konnte nicht automatisch installiert werden.\n\n"
             "Linux, im Terminal:\n"
             f"  python3 -m pip install --target \"{ziel}\" --only-binary=:all: --python-version {ver} --no-deps shapely\n\n"
             "(Bei FreeCAD aus der Paketverwaltung geht auch: sudo apt install python3-shapely)\n\n"
             "Danach das Makro erneut starten. Details stehen in der Berichtsansicht.")
    return False

def _module_laden(ordner, material, massstab):
    if ordner not in sys.path: sys.path.insert(0, ordner)
    import h0lib
    importlib.reload(h0lib)
    h0lib.T = material; h0lib.M = massstab; h0lib.KERF = 0.0
    h0lib.FINGER = 8.0 if material <= 2 else 10.0
    import h0_modelle
    importlib.reload(h0_modelle)   # Masse werden mit dem gewaehlten Massstab neu berechnet
    return h0lib, h0_modelle

FARBEN = {"holz": (0.88, 0.76, 0.55), "fenster": (0.80, 0.68, 0.48), "servo": (0.25, 0.45, 0.85),
          "weiss": (0.95, 0.95, 0.95), "metall": (0.65, 0.66, 0.70), "seil": (0.15, 0.15, 0.15)}

def _vec(p):
    import FreeCAD as App
    return App.Vector(float(p[0]), float(p[1]), float(p[2]))

def _ist_affin(f, b):
    p0, px, py = f(0, 0), f(1, 0), f(0, 1)
    ex = [px[i] - p0[i] for i in range(3)]; ey = [py[i] - p0[i] for i in range(3)]
    for x, y in ((b[0], b[1]), (b[2], b[3]), (b[0], b[3]), (b[2], b[1]), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)):
        q = f(x, y); r = [p0[i] + x * ex[i] + y * ey[i] for i in range(3)]
        if max(abs(q[i] - r[i]) for i in range(3)) > 1e-4: return None
    return p0, ex, ey

def _ringe(geom):
    for g in getattr(geom, "geoms", [geom]):
        if g.is_empty or g.geom_type != "Polygon": continue
        yield g

def _prisma(poly, dicke):
    """Flaeche (mit Loechern) -> Prisma in z-Richtung, lokal."""
    import Part, FreeCAD as App
    def wire(coords):
        pts = [App.Vector(x, y, 0) for x, y in coords]
        if (pts[0] - pts[-1]).Length > 1e-9: pts.append(pts[0])
        return Part.makePolygon(pts)
    solids = []
    for g in _ringe(poly):
        g = g.simplify(0.01, preserve_topology=True)
        aussen = Part.Face(wire(list(g.exterior.coords)))
        s = aussen.extrude(App.Vector(0, 0, dicke))
        loecher = [Part.Face(wire(list(i.coords))).extrude(App.Vector(0, 0, dicke)) for i in g.interiors if len(i.coords) > 3]
        if loecher:
            s = s.cut(loecher[0].multiFuse(loecher[1:]) if len(loecher) > 1 else loecher[0])
        solids.append(s)
    if not solids: return None
    return solids[0] if len(solids) == 1 else solids[0].multiFuse(solids[1:])

def _teil_form(t, T):
    """Extrudiertes Teil in Modelllage; None, wenn es keine ebene Lage hat."""
    import FreeCAD as App
    if t.pose is None: return None
    b = t.outer.bounds
    aff = _ist_affin(t.pose, b)
    if aff is None: return None
    p0, ex, ey = aff
    ez = [ex[1] * ey[2] - ex[2] * ey[1], ex[2] * ey[0] - ex[0] * ey[2], ex[0] * ey[1] - ex[1] * ey[0]]
    nz = math.sqrt(sum(c * c for c in ez)) or 1.0
    ez = [c / nz for c in ez]
    geom = t.outer
    for h in t.holes: geom = geom.difference(h)
    if t.aussen is not None and len(t.aussen) == 2:
        t.aussen = (t.aussen[0], t.aussen[1], 0.0)
    if t.aussen is not None:
        a = t.aussen
        d = sum(ez[i] * a[i] for i in range(3))
        dicke = T if a[2] > 0.3 else -T
        if d < 0: dicke = -dicke
        z0 = 0.0
    else:
        dicke, z0 = T, -T / 2
    s = _prisma(geom, abs(dicke))
    if s is None: return None
    if dicke < 0: s.translate(App.Vector(0, 0, -abs(dicke)))
    if z0: s.translate(App.Vector(0, 0, z0))
    m = App.Matrix(ex[0], ey[0], ez[0], p0[0], ex[1], ey[1], ez[1], p0[1], ex[2], ey[2], ez[2], p0[2], 0, 0, 0, 1)
    return s.transformGeometry(m)

def _gruppe(doc, gruppen, name):
    if name not in gruppen:
        g = doc.addObject("App::DocumentObjectGroup", name.replace(" ", "_")[:60]); g.Label = name
        gruppen[name] = g
    return gruppen[name]


# ---------------- Tabelle "parameter" ----------------
TAB = "parameter"
ERSTE_ZEILE = 6   # ab hier stehen die Modellparameter

def _alias(text, belegt):
    import re
    a = re.sub(r"[^A-Za-z0-9_]", "_", text)
    if not a or a[0].isdigit(): a = "p_" + a
    while a in belegt: a += "_"
    belegt.add(a)
    return a

def _tabelle_suchen(doc):
    if doc is None: return None
    for o in doc.Objects:
        if getattr(o, "TypeId", "") == "Spreadsheet::Sheet" and (o.Label == TAB or o.Name == TAB):
            return o
    return None

def _zelle_lesen(tab, zelle):
    import ast
    try: v = tab.get(zelle)
    except Exception: return None
    if hasattr(v, "Value"): v = v.Value          # Quantity -> Zahl
    if isinstance(v, str):
        s = v.strip()
        try: return ast.literal_eval(s)
        except Exception: return s
    if isinstance(v, float) and v.is_integer(): return int(v)
    return v

def tabelle_lesen(tab):
    """-> (modell, material, massstab, parameter) aus der Tabelle 'parameter'."""
    modell = str(_zelle_lesen(tab, "B2"))
    material = float(_zelle_lesen(tab, "B3")); massstab = _zelle_lesen(tab, "B4")
    massstab = int(massstab) if float(massstab).is_integer() else float(massstab)
    param, z = {}, ERSTE_ZEILE
    while True:
        try: name = tab.getContents(f"A{z}")
        except Exception: name = ""
        name = (name or "").lstrip("'").strip()
        if not name: break
        if "." in name:
            d, k = name.split(".", 1)
            param.setdefault(d, {})[k] = _zelle_lesen(tab, f"B{z}")
        else:
            param[name] = _zelle_lesen(tab, f"B{z}")
        z += 1
    return modell, material, massstab, param

def _setze(tab, zelle, wert):
    if isinstance(wert, bool) or not isinstance(wert, (int, float)):
        tab.set(zelle, "'" + repr(wert) if not isinstance(wert, str) else "'" + wert)
    else:
        tab.set(zelle, repr(float(wert)) if isinstance(wert, float) else str(wert))

def tabelle_schreiben(doc, modell, material, massstab, param, M):
    tab = doc.addObject("Spreadsheet::Sheet", TAB); tab.Label = TAB
    belegt = set()
    tab.set("A1", "Parameter"); tab.set("B1", "Wert"); tab.set("C1", "Hinweis")
    tab.set("A2", "Modell"); tab.set("B2", "'" + modell); tab.set("C2", "nicht aendern")
    tab.set("A3", "Material"); _setze(tab, "B3", float(material)); tab.set("C3", "Materialstaerke in mm (1.5 / 3.0)")
    tab.set("A4", "Massstab"); _setze(tab, "B4", int(massstab)); tab.set("C4", "87 = H0, 120 = TT, 160 = N")
    for z, a in ((3, "Material"), (4, "Massstab")):
        try: tab.setAlias(f"B{z}", _alias(a, belegt))
        except Exception: pass
    tab.set("A5", "'Werte aendern, dann Makro H0_Neu_aufbauen (oder dieses Makro) erneut ausfuehren")
    z = ERSTE_ZEILE
    for dname in sorted(param):
        wert = param[dname]
        if isinstance(wert, dict):
            for k, v in wert.items():
                tab.set(f"A{z}", "'" + f"{dname}.{k}"); _setze(tab, f"B{z}", v)
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    try: tab.setAlias(f"B{z}", _alias(f"{dname}_{k}", belegt))
                    except Exception: pass
                else:
                    tab.set(f"C{z}", "'Python-Schreibweise, z. B. (1.6, 0.8) oder ['L', 'R']")
                z += 1
        else:
            tab.set(f"A{z}", "'" + dname); _setze(tab, f"B{z}", wert)
            tab.set(f"C{z}", "'Liste in Python-Schreibweise"); z += 1
    if not param:
        fn = getattr(M.MODELLE.get(modell), "__name__", "?")
        tab.set(f"A{z}", "'(keine)"); tab.set(f"C{z}", "'Masse stehen in " + fn + "() in h0_modelle.py")
    try:
        tab.setColumnWidth("A", 190); tab.setColumnWidth("B", 170); tab.setColumnWidth("C", 330)
        tab.setStyle("A1:C1", "bold")
    except Exception:
        pass
    return tab

def _modell_parameter(M, modell, vorgabe):
    """Aktuelle Werte aller Parameter-Tabellen, die das Modell nutzt (Vorgabe aus dem Makro)."""
    out = {}
    for name in (vorgabe or {}):
        ziel = getattr(M, name, None)
        if isinstance(ziel, dict): out[name] = dict(ziel)
        elif isinstance(ziel, list): out[name] = list(ziel)
    return out

def neu_aufbauen(ordner=None):
    """Liest die Tabelle 'parameter' des aktiven Dokuments und baut das Modell darin neu."""
    import FreeCAD as App
    tab = _tabelle_suchen(App.ActiveDocument)
    if tab is None:
        _hinweis("Im aktiven Dokument gibt es keine Tabelle 'parameter'.\nErst ein H0_<Modell>-Makro ausfuehren.")
        return None
    modell, material, massstab, param = tabelle_lesen(tab)
    return baue(modell, material, massstab, param, ordner, aus_tabelle=True)

def baue(modell, material=1.5, massstab=87, parameter=None, ordner=None, aus_tabelle=False):
    """Baut das Modell. Hat das aktive Dokument schon eine Tabelle 'parameter' fuer dieses Modell,
    gelten deren Werte und das Modell wird dort neu aufgebaut; sonst neues Dokument + neue Tabelle."""
    try:
        return _baue(modell, material, massstab, parameter, ordner, aus_tabelle)
    except Exception:
        import traceback
        tb = traceback.format_exc()
        print(tb)
        _hinweis("Fehler beim Erzeugen von " + modell + ":\n\n" + tb[-1500:])
        return None

def _baue(modell, material=1.5, massstab=87, parameter=None, ordner=None, aus_tabelle=False):
    import FreeCAD as App, Part
    ordner = ordner or os.path.dirname(os.path.abspath(__file__))
    if not _shapely_bereitstellen(): return None
    doc = None
    tab = _tabelle_suchen(App.ActiveDocument)
    if tab is not None and not aus_tabelle:
        try:
            m2, mat2, ms2, p2 = tabelle_lesen(tab)
            if m2 == modell:
                doc, material, massstab, parameter = App.ActiveDocument, mat2, ms2, p2
        except Exception as e:
            print("Tabelle 'parameter' nicht lesbar:", e)
    elif tab is not None and aus_tabelle:
        doc = App.ActiveDocument
    h0lib, M = _module_laden(ordner, material, massstab)
    M.T = material
    for name, werte in (parameter or {}).items():
        ziel = getattr(M, name, None)
        if isinstance(ziel, dict): ziel.update(werte)
        elif isinstance(ziel, list): ziel[:] = werte
    if ordner not in sys.path: sys.path.insert(0, ordner)
    import zinken
    importlib.reload(zinken)
    teile = M.aufbauen(modell)
    if doc is None:
        doc = App.newDocument(modell)
        tabelle_schreiben(doc, modell, material, massstab, _modell_parameter(M, modell, parameter), M)
    else:
        # altes Modell entfernen, Tabelle behalten
        for o in list(doc.Objects):
            if getattr(o, "TypeId", "") != "Spreadsheet::Sheet":
                try: doc.removeObject(o.Name)
                except Exception: pass
    gruppen, flach, n = {}, [], 0
    for t in teile:
        name = t.name
        if getattr(t, "nur3d", False):
            if getattr(t, "quader", None):
                x0, y0, z0, dx, dy, dz = t.quader
                s = Part.makeBox(dx, dy, dz, App.Vector(x0, y0, z0)); grp = "Zubehoer (Dummy)"
            elif getattr(t, "zyl", None):
                cx, cy, z0, r1, r2, h = t.zyl
                pos = App.Vector(cx, cy, z0)
                aussen = Part.makeCone(r1, r2, h, pos) if abs(r1 - r2) > 1e-6 else Part.makeCylinder(r1, h, pos)
                ri1, ri2 = max(r1 - material, 0.5), max(r2 - material, 0.5)
                innen = Part.makeCone(ri1, ri2, h, pos) if abs(ri1 - ri2) > 1e-6 else Part.makeCylinder(ri1, h, pos)
                s = aussen.cut(innen); grp = "Biegeholz (Rundkoerper)"
            elif getattr(t, "rolle", None):
                P0, P1, r = t.rolle
                p0, p1 = _vec(P0), _vec(P1)
                s = Part.makeCylinder(r, (p1 - p0).Length, p0, p1 - p0); grp = "Zubehoer (Dummy)"
            elif t.mat == "seil":
                b = t.outer.bounds
                p0, p1 = _vec(t.pose(0, 0)), _vec(t.pose(b[2], 0))
                if (p1 - p0).Length < 1e-6: continue
                s = Part.makeCylinder(0.25, (p1 - p0).Length, p0, p1 - p0); grp = "Seile und Draehte"
            else:
                continue
            o = doc.addObject("Part::Feature", "Teil"); o.Label = name; o.Shape = s
            _gruppe(doc, gruppen, grp).addObject(o)
            try: o.ViewObject.ShapeColor = FARBEN.get(t.mat, FARBEN["holz"])
            except Exception: pass
            continue
        s = _teil_form(t, h0lib.dicke(t))
        if s is None:
            flach.append(t); continue
        o = doc.addObject("Part::Feature", "Teil"); o.Label = name; o.Shape = s
        _gruppe(doc, gruppen, name.split(" - ")[0] if " - " in name else modell).addObject(o)
        try: o.ViewObject.ShapeColor = FARBEN.get(t.mat, FARBEN["holz"])
        except Exception: pass
        n += 1
    # flache Einzelteile neben das Modell legen
    if flach:
        xs = []
        for o in doc.Objects:
            s_ = getattr(o, "Shape", None)
            if s_ is not None and not s_.isNull(): xs.append(s_.BoundBox)
        x0 = (max(bb.XMax for bb in xs) + 30) if xs else 0.0
        x, y, zeile = x0, 0.0, 0.0
        for t in flach:
            geom = t.outer
            for h in t.holes: geom = geom.difference(h)
            b = geom.bounds
            s = _prisma(geom, h0lib.dicke(t))
            if s is None: continue
            w, h = b[2] - b[0], b[3] - b[1]
            if x + w > x0 + 400: x, y, zeile = x0, y + zeile + 5, 0.0
            s.translate(App.Vector(x - b[0], y - b[1], 0))
            o = doc.addObject("Part::Feature", "Teil"); o.Label = t.name; o.Shape = s
            _gruppe(doc, gruppen, "Einzelteile flach").addObject(o)
            try: o.ViewObject.ShapeColor = FARBEN["holz"]
            except Exception: pass
            x += w + 5; zeile = max(zeile, h)
    doc.recompute()
    try:
        import FreeCADGui as Gui
        Gui.activeDocument().activeView().viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")
    except Exception:
        pass
    print(f"H0-Lasersatz: {modell} - {n} Teile platziert, {len(flach)} flach, Material {material} mm, 1:{massstab}")
    return doc
