"""Erzeugt fuer jedes Modell ein parametrierbares FreeCAD-Makro (freecad_makros/H0_<Modell>.FCMacro)
und kopiert die benoetigten Module dazu: der Ordner freecad_makros/ ist danach vollstaendig und wird
als Ganzes in den FreeCAD-Makroordner kopiert."""
import inspect, re, pprint, os, sys, shutil
HIER = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(os.path.dirname(HIER), "generator")
sys.path.insert(0, GEN)
import h0_modelle as M
glob = {k: v for k, v in vars(M).items() if k.isupper() and isinstance(v, (dict, list)) and k not in ("MODELLE", "LAYOUT", "ZUB_NAMEN")}
def runde(v):
    if isinstance(v, float): return round(v, 2)
    if isinstance(v, dict): return {k: runde(x) for k, x in v.items()}
    if isinstance(v, list): return [runde(x) for x in v]
    if isinstance(v, tuple): return tuple(runde(x) for x in v)
    return v
def refs(fn, seen=None, tiefe=0):
    seen = seen if seen is not None else set(); out = set()
    if fn in seen or tiefe > 3: return out
    seen.add(fn)
    try: src = inspect.getsource(fn)
    except Exception: return out
    for k in glob:
        if re.search(r'\b' + k + r'\b', src): out.add(k)
    for n in set(re.findall(r'\b([a-z_][a-z0-9_]+)\s*\(', src)):
        f = getattr(M, n, None)
        if inspect.isfunction(f) and f.__module__ == M.__name__: out |= refs(f, seen, tiefe + 1)
    return out
TPL = open(os.path.join(HIER, "makro_vorlage.txt")).read()
os.makedirs("freecad_makros", exist_ok=True)
for name, fn in M.MODELLE.items():
    ks = sorted(refs(fn) | (refs(M.LAYOUT[name]) if name in M.LAYOUT else set()))
    if ks:
        body = "PARAMETER = {\n" + "".join(f"    {k!r}: " + pprint.pformat(runde(glob[k]), width=90, sort_dicts=False).replace("\n", "\n        ") + ",\n" for k in ks) + "}\n# Werte aendern, speichern, Makro neu starten. Bedeutung der Werte: Kommentare in h0_modelle.py"
    else:
        body = "PARAMETER = {}   # Die Masse dieses Modells stehen direkt in der Funktion " + fn.__name__ + "() in h0_modelle.py"
    open(f"freecad_makros/H0_{name}.FCMacro", "w").write(TPL.replace("{name}", name).replace("{params}", body))
shutil.copy(os.path.join(HIER, "makro_neu_aufbauen.txt"), "freecad_makros/H0_Neu_aufbauen.FCMacro")
shutil.copy(os.path.join(HIER, "h0_freecad.py"), "freecad_makros")
for m in ("h0lib.py", "h0_modelle.py", "zinken.py", "drehteile.py", "weiche_cgleis.json"):
    if os.path.exists(os.path.join(GEN, m)): shutil.copy(os.path.join(GEN, m), "freecad_makros")
print(len(M.MODELLE), "Makros erzeugt + H0_Neu_aufbauen, Module kopiert -> freecad_makros/")
