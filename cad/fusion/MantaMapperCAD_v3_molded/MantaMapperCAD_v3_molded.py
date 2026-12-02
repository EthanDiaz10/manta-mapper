"""Manta Mapper M2.7 (v3): the molded fiberglass pod and its PETG molds, built in Fusion 360 from the recipe.

This is the third CAD iteration, kept beside the earlier ones (see
``cad/iterations/README.md``): ``MantaMapperCAD`` builds the printed pod
(1.84 m in its first run, the 1.92 m printed-pod test build now), and this
folder builds the composite build's molded pod from ``manta_cad_molded.json``:

* the glass shell, belly core, carbon strips and lid glass as reference
  bodies (not printed);
* the printed internals bonded into the shell (root plates, inner ribs,
  battery tray, hatch frames and lid frames, nose ring), the nacelle, camera
  mount, battery stops and TPU nose cap;
* the eight PETG mold tiles (top and bottom halves, four tiles each). They
  enclose the pod, so they are built hidden: switch the ``mold_*``
  components on in the browser to see them.

Every printed part, molds included, is exported as an STL. Regenerate the
recipe first if the design changed:

    python -m manta_mapper.cad --json cad/manta_cad_molded.json

What follows is the M2.3 interpreter, unchanged apart from the file names
and the hidden molds.

This script is deliberately thin. All the design logic (where the pod is
split, where the spar sleeves, hatches, tray, camera and motor go, how big
everything is) lives in ``src/manta_mapper/cad.py`` and is tested in plain
Python. The pipeline writes it out as ``cad/manta_cad.json``: a list of named
solids made from nine primitive operations, and a list of parts. This script
only interprets those operations:

* ``loft``: a Fusion loft through closed sketch sections (each a fitted spline
  from the trailing edge round the nose and back, closed by a short line);
* ``box`` / ``cyl``: TemporaryBRepManager primitives;
* ``prism``: a sketch polygon extruded;
* ``move`` / ``rotate`` / ``union`` / ``inter`` / ``diff``: TemporaryBRepManager
  transforms and booleans.

Each part becomes its own component (one base feature per part), and every
printed part is exported as an STL.

M2.5 electronics: the bought parts (battery, flight controller, Pi, camera,
GPS, motor, prop, servos...) and the wiring are recipe solids too, built
from their datasheets. If a STEP model of a part is in ``electronics_step/``
(next to this script, or ``cad/electronics_step/`` in the repo) under the
file name the recipe gives, the script imports it instead and fits it into
the same place: it turns the model so its bounding box lines up with the
datasheet envelope, then centres it. ``electronics_step/overrides.json`` can
give a fixed turn for a model the automatic fit gets wrong, e.g.
``{"elec_gps": [[1, 0, 0, 180]]}`` (axis x, y, z and degrees, in the part's
own frame, applied before it is placed).

Run: Utilities > Add-Ins > Scripts and Add-Ins > + (My Scripts) > pick this
folder, then Run. Regenerate the JSON first if the design changed:

    python -m manta_mapper.cad --json cad/manta_cad.json
"""

import json
import math
import os
import time
import traceback

import adsk.core
import adsk.fusion

CM = 0.1  # the recipe is in mm; Fusion's internal length unit is the cm
HERE = os.path.dirname(os.path.abspath(__file__))
# Standalone download: manta_cad.json sits next to this script and the STLs
# go beside it. Inside the repo: cad/manta_cad.json and cad/stl_fusion.
_LOCAL_JSON = os.path.join(HERE, "manta_cad_molded.json")
if os.path.exists(_LOCAL_JSON):
    DEFAULT_JSON = _LOCAL_JSON
    DEFAULT_STL = os.path.join(HERE, "stl_fusion_molded")
else:
    DEFAULT_JSON = os.path.normpath(os.path.join(HERE, "..", "..", "manta_cad_molded.json"))
    DEFAULT_STL = os.path.normpath(os.path.join(HERE, "..", "..", "stl_fusion_molded"))
SHOW_MOLDS = False  # the tiles enclose the pod: build them hidden
STEP_DIRS = [os.path.join(HERE, "electronics_step"), os.path.normpath(os.path.join(HERE, "..", "..", "electronics_step"))]


def P(p):
    return adsk.core.Point3D.create(p[0] * CM, p[1] * CM, p[2] * CM)


class Builder:
    """Evaluates recipe solids into TemporaryBRep bodies (cached; callers get copies)."""

    def __init__(self, root, solids, log):
        self.root = root
        self.solids = solids
        self.tbm = adsk.fusion.TemporaryBRepManager.get()
        self.cache = {}
        self.log = log

    def get(self, name):
        if name not in self.cache:
            self.cache[name] = self._make(name)
        return self.tbm.copy(self.cache[name])

    # --- operations -------------------------------------------------------
    def _make(self, name):
        d = self.solids[name]
        op = d["op"]
        tbm = self.tbm
        if op == "loft":
            return self._loft(d["sections"])
        if op == "box":
            lo, hi = d["lo"], d["hi"]
            c = [(a + b) / 2 for a, b in zip(lo, hi)]
            obb = adsk.core.OrientedBoundingBox3D.create(
                P(c), adsk.core.Vector3D.create(1, 0, 0), adsk.core.Vector3D.create(0, 1, 0),
                (hi[0] - lo[0]) * CM, (hi[1] - lo[1]) * CM, (hi[2] - lo[2]) * CM)
            return tbm.createBox(obb)
        if op == "cyl":
            return tbm.createCylinderOrCone(P(d["p0"]), d["r0"] * CM, P(d["p1"]), d["r1"] * CM)
        if op == "prism":
            return self._prism(d["poly"], d["z0"], d["z1"])
        if op == "move":
            b = self.get(d["of"])
            m = adsk.core.Matrix3D.create()
            m.translation = adsk.core.Vector3D.create(*[v * CM for v in d["v"]])
            tbm.transform(b, m)
            return b
        if op == "rotate":
            b = self.get(d["of"])
            m = adsk.core.Matrix3D.create()
            m.setToRotation(math.radians(d["deg"]), adsk.core.Vector3D.create(*d["axis"]), P(d["origin"]))
            tbm.transform(b, m)
            return b
        if op in ("union", "inter", "diff"):
            if op == "diff":
                target, tools = self.get(d["of"]), d["items"]
                kind = adsk.fusion.BooleanTypes.DifferenceBooleanType
            else:
                target, tools = self.get(d["items"][0]), d["items"][1:]
                kind = (adsk.fusion.BooleanTypes.UnionBooleanType if op == "union"
                        else adsk.fusion.BooleanTypes.IntersectionBooleanType)
            for t in tools:
                if not tbm.booleanOperation(target, self.get(t), kind):
                    self.log.append(f"{name}: boolean {op} with {t} failed")
            return target
        raise ValueError(f"unknown op {op}")

    def _loft(self, sections):
        root = self.root
        sketches = []
        loft_in = root.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        for sec in sections:
            sk = root.sketches.add(root.xYConstructionPlane)  # XY sketch: sketch space == model space
            sk.isComputeDeferred = True
            pts = adsk.core.ObjectCollection.create()
            for p in sec:
                pts.add(P(p))
            spline = sk.sketchCurves.sketchFittedSplines.add(pts)
            sk.sketchCurves.sketchLines.addByTwoPoints(spline.endSketchPoint, spline.startSketchPoint)
            sk.isComputeDeferred = False
            path = root.features.createPath(spline, True)
            loft_in.loftSections.add(path)
            sketches.append(sk)
        loft_in.isSolid = True
        feat = root.features.loftFeatures.add(loft_in)
        body = self.tbm.copy(feat.bodies.item(0))
        feat.deleteMe()
        for sk in sketches:
            sk.deleteMe()
        return body

    def _prism(self, poly, z0, z1):
        root = self.root
        sk = root.sketches.add(root.xYConstructionPlane)
        sk.isComputeDeferred = True
        lines = sk.sketchCurves.sketchLines
        pts = [adsk.core.Point3D.create(x * CM, y * CM, 0) for x, y in poly]
        first = prev = None
        for i in range(len(pts)):
            a = prev.endSketchPoint if prev else pts[0]
            b = pts[(i + 1) % len(pts)] if i < len(pts) - 1 else first.startSketchPoint
            prev = lines.addByTwoPoints(a, b)
            first = first or prev
        sk.isComputeDeferred = False
        prof = sk.profiles.item(0)
        ext = root.features.extrudeFeatures
        inp = ext.createInput(prof, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        inp.startExtent = adsk.fusion.OffsetStartDefinition.create(adsk.core.ValueInput.createByReal(z0 * CM))
        inp.setDistanceExtent(False, adsk.core.ValueInput.createByReal((z1 - z0) * CM))
        feat = ext.add(inp)
        body = self.tbm.copy(feat.bodies.item(0))
        feat.deleteMe()
        sk.deleteMe()
        return body


# --- M2.5: STEP models and colours ---------------------------------------------------


def find_step(fname):
    for d in STEP_DIRS:
        for ext in ("", ".step", ".stp", ".STEP", ".STP"):
            f = os.path.join(d, os.path.splitext(fname)[0] + ext) if ext else os.path.join(d, fname)
            if os.path.isfile(f):
                return f
    return None


def load_overrides():
    for d in STEP_DIRS:
        f = os.path.join(d, "overrides.json")
        if os.path.isfile(f):
            with open(f) as fh:
                return json.load(fh)
    return {}


def _rot(axis, deg):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(deg), adsk.core.Vector3D.create(*axis), adsk.core.Point3D.create(0, 0, 0))
    return m


def _move(v):
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(*[c * CM for c in v])
    return m


def _then(m, n):
    """m followed by n."""
    r = m.copy()
    r.transformBy(n)
    return r


def _perm_rotations():
    """The 24 right-angle rotations, as (Matrix3D, permutation of the axes it makes)."""
    out = []
    for perm in ((0, 1, 2), (1, 2, 0), (2, 0, 1), (1, 0, 2), (0, 2, 1), (2, 1, 0)):
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1):
                    cols = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
                    for i, (p, sg) in enumerate(zip(perm, (sx, sy, sz))):
                        cols[i][p] = sg  # model axis i -> part axis p
                    det = (cols[0][0] * (cols[1][1] * cols[2][2] - cols[1][2] * cols[2][1])
                           - cols[0][1] * (cols[1][0] * cols[2][2] - cols[1][2] * cols[2][0])
                           + cols[0][2] * (cols[1][0] * cols[2][1] - cols[1][1] * cols[2][0]))
                    if det != 1:
                        continue
                    m = adsk.core.Matrix3D.create()
                    m.setWithCoordinateSystem(adsk.core.Point3D.create(0, 0, 0),
                                              adsk.core.Vector3D.create(*cols[0]), adsk.core.Vector3D.create(*cols[1]),
                                              adsk.core.Vector3D.create(*cols[2]))
                    out.append((m, perm))
    return out


def import_step(design, root, part, path, overrides, log):
    """Import a STEP file as a new component and fit it into the part's datasheet envelope."""
    before = root.occurrences.count
    im = adsk.core.Application.get().importManager
    opts = im.createSTEPImportOptions(path)
    im.importToTarget(opts, root)
    if root.occurrences.count <= before:
        raise RuntimeError("STEP import made no component")
    occ = root.occurrences.item(root.occurrences.count - 1)
    occ.component.name = part["name"]
    pl = part["place"]
    lo, hi = pl["local_lo"], pl["local_hi"]
    size = [hi[i] - lo[i] for i in range(3)]
    bb = occ.boundingBox
    mn, mx = bb.minPoint, bb.maxPoint
    dims = [(mx.x - mn.x) / CM, (mx.y - mn.y) / CM, (mx.z - mn.z) / CM]
    ctr = [(mx.x + mn.x) / 2 / CM, (mx.y + mn.y) / 2 / CM, (mx.z + mn.z) / 2 / CM]
    m = _move([-c for c in ctr])  # model centred on its own bounding box
    if part["name"] in overrides:
        for ax, ay, az, deg in overrides[part["name"]]:
            m = _then(m, _rot((ax, ay, az), deg))
    else:  # turn it so its bounding box best matches the datasheet envelope
        best = None
        for rm, perm in _perm_rotations():
            d = [0, 0, 0]
            for i in range(3):
                d[perm[i]] = dims[i]
            err = sum(abs(d[i] - size[i]) / max(size[i], 1) for i in range(3))
            if best is None or err < best[0] - 1e-9:
                best = (err, rm, d)
        m = _then(m, best[1])
        if best[0] > 0.6:
            log.append(f"{part['name']}: STEP model is {best[2][0]:.0f} x {best[2][1]:.0f} x {best[2][2]:.0f} mm, datasheet "
                       f"{size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} mm: check units/variant, or add an override")
    m = _then(m, _move([(lo[i] + hi[i]) / 2 for i in range(3)]))  # into the envelope
    for axis, deg in pl["rot"]:
        m = _then(m, _rot(axis, deg))
    m = _then(m, _move(pl["t"]))
    try:
        occ.transform2 = m
    except Exception:
        occ.transform = m
    return occ


def appearance_for(design, hex_colour, cache):
    """A plain coloured plastic appearance (best effort: returns None if the library isn't found)."""
    if hex_colour in cache:
        return cache[hex_colour]
    app = adsk.core.Application.get()
    a = None
    try:
        base = None
        for i in range(app.materialLibraries.count):
            lib = app.materialLibraries.item(i)
            if "Appearance" not in lib.name:
                continue
            for j in range(lib.appearances.count):
                ap = lib.appearances.item(j)
                if ap.name.startswith("Plastic - Matte"):
                    base = ap
                    break
            if base:
                break
        if base:
            a = design.appearances.addByCopy(base, "MM " + hex_colour)
            r, g, b = (int(hex_colour[k:k + 2], 16) for k in (1, 3, 5))
            for k in range(a.appearanceProperties.count):
                prop = a.appearanceProperties.item(k)
                if prop.objectType == adsk.core.ColorProperty.classType():
                    prop.value = adsk.core.Color.create(r, g, b, 255)
                    break
    except Exception:
        a = None
    cache[hex_colour] = a
    return a


def add_part(root, name, temp_body):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    base = comp.features.baseFeatures.add()
    base.startEdit()
    body = comp.bRepBodies.add(temp_body, base)
    base.finishEdit()
    body = comp.bRepBodies.item(comp.bRepBodies.count - 1)
    body.name = name
    return comp, body, occ


def mirror_part(comp, body, name):
    """Left-hand copy of a right-hand reference part (mirrored about the XZ plane)."""
    objs = adsk.core.ObjectCollection.create()
    objs.add(body)
    inp = comp.features.mirrorFeatures.createInput(objs, comp.xZConstructionPlane)
    feat = comp.features.mirrorFeatures.add(inp)
    feat.bodies.item(0).name = name


def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        path = DEFAULT_JSON
        if not os.path.exists(path):
            dlg = ui.createFileDialog()
            dlg.title = "Manta Mapper: pick cad/manta_cad_molded.json"
            dlg.filter = "Recipe (*.json)"
            if dlg.showOpen() != adsk.core.DialogResults.DialogOK:
                return
            path = dlg.filename
        with open(path) as f:
            data = json.load(f)
        recipe = data["recipe"]
        parts = recipe["parts"]

        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        doc.name = "Manta Mapper M2.7 molded pod (v3)"
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        root = design.rootComponent

        log = []
        builder = Builder(root, recipe["solids"], log)
        overrides = load_overrides()
        colours = {}
        steps_used = []
        prog = ui.createProgressDialog()
        prog.isCancelButtonShown = True
        prog.show("Manta Mapper", "Building %v of %m: %p %", 0, len(parts), 1)
        t0 = time.time()
        made = []
        for i, p in enumerate(parts):
            if prog.wasCancelled:
                break
            prog.message = f"{p['name']} ({i + 1} of {len(parts)})"
            prog.progressValue = i
            adsk.doEvents()
            try:
                step = p.get("step") and find_step(p["step"]["file"])
                if step:
                    try:
                        import_step(design, root, p, step, overrides, log)
                        steps_used.append(os.path.basename(step))
                        continue
                    except Exception:
                        log.append(f"{p['name']}: STEP import failed ({traceback.format_exc().splitlines()[-1]}); "
                                   "using the datasheet model")
                comp, body, occ = add_part(root, p["name"], builder.get(p["solid"]))
                if p.get("group") == "mold" and not SHOW_MOLDS:
                    occ.isLightBulbOn = False
                if p.get("colour"):
                    ap = appearance_for(design, p["colour"], colours)
                    if ap:
                        body.appearance = ap
                if not p["printed"]:
                    comp.isLightBulbOn = True
                    if p["name"].endswith("_R"):
                        mirror_part(comp, body, p["name"][:-2] + "_L")
                made.append((p, body))
            except Exception:
                log.append(f"{p['name']}: {traceback.format_exc().splitlines()[-1]}")
        prog.hide()

        # STLs of the printed parts
        out = DEFAULT_STL
        try:
            design.snapshots.add()  # keep the STEP placements in a parametric design
        except Exception:
            pass
        step_txt = (f"STEP models used: {', '.join(steps_used)}\n\n" if steps_used else
                    "No STEP models found: every bought part is the datasheet model.\n\n")
        if ui.messageBox(f"Built {len(made) + len(steps_used)} of {len(parts)} parts in {time.time() - t0:.0f} s.\n{step_txt}"
                         f"Mold tiles are hidden (switch the mold_ components on to see them).\n\n"
                         f"Export the printed parts and mold tiles as STL to\n{out} ?", "Manta Mapper",
                         adsk.core.MessageBoxButtonTypes.YesNoButtonType) == adsk.core.DialogResults.DialogYes:
            os.makedirs(out, exist_ok=True)
            em = design.exportManager
            for p, body in made:
                if not p["printed"]:
                    continue
                opts = em.createSTLExportOptions(body, os.path.join(out, p["name"] + ".stl"))
                opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
                em.execute(opts)
        if log:
            ui.messageBox("Finished with problems:\n\n" + "\n".join(log[:30]), "Manta Mapper")
    except Exception:
        if ui:
            ui.messageBox("Failed:\n{}".format(traceback.format_exc()))
