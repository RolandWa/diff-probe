"""make_clip_plate.py - ready-to-print Bambu Studio project (3MF) with a batch plate of N cable clips DP-M-104-C for the user's H2D / white PETG, sliced headless to prove it opens and to report time / mass / supports.

PURPOSE
    Prints the standard AutoProbe-interface cable clip in a batch (default 20 pieces) flat on their plan profile (the curls bend in the layer plane, no support), all on ONE plate, with the user's own H2D / PETG / support settings
    taken from a template project (Metadata/project_settings.config). The generator is a trimmed copy of make_bambu_project.py of the diff-probe enclosure v03 (verified there).

USAGE
    cd ...\\diff-probe\\Autoprobe\\autoprobe\\cad\\cable_clip ; python -B cable_clip.py   (writes out\\DP-M-104-C_cable_clip.stl first)
    python -B make_clip_plate.py [--copies 20] [--no-slice]
    Environment: Python 3.12, numpy, trimesh; Bambu Studio 2.9.x (BAMBU_STUDIO_EXE); template project TEMPLATE_3MF.
    Output: bambu\\Clips_x20_H2D_PETG.3mf, bambu\\plate_1.gcode (check slice, not for sending), bambu\\slice_report.txt. Exit 0 when the slice returned 0.
    Example: python -B make_clip_plate.py --copies 20   -> "plate 1 (...): time=... filament=... g ... support-blocks=0", exit 0.

PARAMETERS / CONSTANTS
    STL_NAME       out\\DP-M-104-C_cable_clip.stl (print orientation: lying flat on the plan profile, 8 mm tall).
    COPIES         number of clips on the plate (default 20; the layout is a row layout, ROW_WIDTH 200 mm -> 10 per row at 11.8 + 8 mm gaps; 20 clips occupy about 2 rows x 200 mm x 2 x 14.8 mm, well inside 256 x 256 mm).
    TEMPLATE_3MF   user project with the H2D / PETG / process / support settings (see bambu_slice_stl.py of the Mechanical_Hardware_Database).
    BED, STRIDE_X, GAP, ROW_WIDTH   as in make_bambu_project.py (BED 350 x 320 assumed for the H2D [?]; the plate also fits 256 x 256).

STATUS
    2026-12-23 adapted; slice rc 0 (see bambu\\slice_report.txt). Nothing printed yet. Changes state: writes only into bambu\\.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile

import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
PRINT_DIR = os.path.join(HERE, "out")
OUT_DIR = os.path.join(HERE, "bambu")
OUT_3MF = os.path.join(OUT_DIR, "Clips_x20_H2D_PETG.3mf")
BAMBU_STUDIO_EXE = r"C:\Program Files\Bambu Studio\bambu-studio.exe"     # installed slicer
TEMPLATE_3MF = (r"C:\Users\RWache\OneDrive - Rockwell Automation, Inc\3d_print\3D-temp\Parkside\01_Cable_Winder\Bambu_Project\Parkside_Winder_H2D_PETG.3mf")
BED = (350.0, 320.0)           # mm, H2D printable area assumed [?]
STRIDE_X = BED[0] * 1.2        # mm, plate-to-plate spacing in X used by Bambu Studio (same as the winder generator)
GAP = 8.0                      # mm between parts on a plate
ROW_WIDTH = 200.0              # mm usable row width before wrapping (tray 63.5 + cap 49.4 + gap fit one row; the plate also fits a 256 x 256 mm bed [?])

COPIES = 20                   # number of clips on the plate (command line --copies overrides)
PLATES = {1: ("Cable clips DP-M-104-C x %d (AutoProbe interface cables)" % COPIES, [("DP-M-104-C_cable_clip", COPIES)])}

NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')


def mesh_xml(mesh, obj_id):
    """Object file for one mesh, centred on its own bounding-box centre (the build item moves it to the bed)."""
    v = mesh.vertices - mesh.bounds.mean(axis=0)
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<model unit="millimeter" xml:lang="en-US" %s>' % NS,
             ' <metadata name="BambuStudio:3mfVersion">1</metadata>', ' <resources>', '  <object id="%d" p:UUID="%s" type="model">' % (obj_id, uuid.uuid4()),
             '   <mesh>', '    <vertices>']
    lines += ['     <vertex x="%.6f" y="%.6f" z="%.6f"/>' % tuple(p) for p in v]
    lines += ['    </vertices>', '    <triangles>']
    lines += ['     <triangle v1="%d" v2="%d" v3="%d"/>' % tuple(f) for f in mesh.faces]
    lines += ['    </triangles>', '   </mesh>', '  </object>', ' </resources>', ' <build/>', '</model>']
    return "\n".join(lines)


def layout(items):
    """Row layout (left to right, wrapping at ROW_WIDTH) of (name, mesh) around the plate centre. Returns [(name, mesh, x, y)] with x, y relative to the plate centre."""
    rows, row, w = [], [], 0.0
    for it in items:
        ex = it[1].extents[0]
        if row and w + GAP + ex > ROW_WIDTH:
            rows.append(row)
            row, w = [], 0.0
        row.append(it)
        w += (GAP if len(row) > 1 else 0.0) + ex
    rows.append(row)
    heights = [max(i[1].extents[1] for i in r) for r in rows]
    total_h = sum(heights) + GAP * (len(rows) - 1)
    out, y = [], -total_h / 2.0
    for r, h in zip(rows, heights):
        width = sum(i[1].extents[0] for i in r) + GAP * (len(r) - 1)
        x = -width / 2.0
        for name, mesh in r:
            out.append((name, mesh, x + mesh.extents[0] / 2.0, y + h / 2.0))
            x += mesh.extents[0] + GAP
        y += h + GAP
    return out


def build():
    os.makedirs(OUT_DIR, exist_ok=True)
    objs = []       # (inner id, outer id, display name, mesh, plate, x, y)
    for plate, (_, parts) in PLATES.items():
        items = []
        for stem, n in parts:
            mesh = trimesh.load(os.path.join(PRINT_DIR, stem + ".stl"), force="mesh")
            for k in range(n):
                items.append((stem if n == 1 else "%s_%d" % (stem, k + 1), mesh))
        for name, mesh, x, y in layout(items):
            idx = len(objs) + 1
            objs.append((idx, 100 + idx, name, mesh, plate, 175.0 + (plate - 1) * STRIDE_X + x, 160.0 + y))
    files, settings, build_items, plate_insts, resources = {}, [], [], {}, []
    for idx, outer, name, mesh, plate, x, y in objs:
        files["3D/Objects/object_%d.model" % idx] = mesh_xml(mesh, idx)
        resources += ['  <object id="%d" p:UUID="%s" type="model">' % (outer, uuid.uuid4()), '   <components>',
                      '    <component p:path="/3D/Objects/object_%d.model" objectid="%d" p:UUID="%s" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>' % (idx, idx, uuid.uuid4()),
                      '   </components>', '  </object>']
        build_items.append('  <item objectid="%d" p:UUID="%s" transform="1 0 0 0 1 0 0 0 1 %.4f %.4f %.6f" printable="1"/>' % (outer, uuid.uuid4(), x, y, mesh.extents[2] / 2.0))
        nf = len(mesh.faces)
        settings.append('  <object id="%d">\n   <metadata key="name" value="%s"/>\n   <metadata key="extruder" value="1"/>\n   <metadata face_count="%d"/>\n'
                        '   <part id="%d" subtype="normal_part" uuid="%s">\n    <metadata key="name" value="%s"/>\n    <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                        '    <metadata key="source_file" value="Clips_DP-M-104-C"/>\n    <mesh_stat face_count="%d" edges_fixed="0" degenerate_facets="0" facets_removed="0" '
                        'facets_reversed="0" backwards_edges="0"/>\n   </part>\n  </object>' % (outer, name, nf, idx, uuid.uuid4(), name, nf))
        plate_insts.setdefault(plate, []).append((outer, 1000 + idx))
    model = ['<?xml version="1.0" encoding="UTF-8"?>', '<model unit="millimeter" xml:lang="en-US" %s>' % NS,
             ' <metadata name="Application">BambuStudio-02.09.02.65</metadata>', ' <metadata name="BambuStudio:3mfVersion">1</metadata>',
             ' <metadata name="Title">cable clips DP-M-104-C (H2D, white PETG)</metadata>', ' <resources>'] + resources + [' </resources>',
             ' <build p:UUID="%s">' % uuid.uuid4()] + build_items + [' </build>', '</model>']
    files["3D/3dmodel.model"] = "\n".join(model)
    plates_xml = []
    for plate, insts in plate_insts.items():
        plates_xml.append('  <plate>\n   <metadata key="plater_id" value="%d"/>\n   <metadata key="plater_name" value="%s"/>\n   <metadata key="locked" value="false"/>\n'
                          '   <metadata key="filament_map_mode" value="Auto For Flush"/>\n   <metadata key="filament_maps" value="2"/>\n'
                          '   <metadata key="filament_volume_maps" value="0"/>' % (plate, PLATES[plate][0]))
        for outer, ident in insts:
            plates_xml.append('   <model_instance>\n    <metadata key="object_id" value="%d"/>\n    <metadata key="instance_id" value="0"/>\n'
                              '    <metadata key="identify_id" value="%d"/>\n   </model_instance>' % (outer, ident))
        plates_xml.append("  </plate>")
    files["Metadata/model_settings.config"] = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "\n".join(settings) + "\n" + "\n".join(plates_xml) + "\n</config>\n"
    with zipfile.ZipFile(TEMPLATE_3MF) as zin:     # the user's own printer / filament / process / support settings
        for n in ("Metadata/project_settings.config", "Metadata/filament_sequence.json", "Metadata/slice_info.config", "Metadata/cut_information.xml"):
            if n in zin.namelist():
                files[n] = zin.read(n)
    files["Metadata/cut_information.xml"] = '<?xml version="1.0" encoding="utf-8"?>\n<objects>\n' + "".join(
        ' <object id="%d">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>\n' % o[1] for o in objs) + '</objects>\n'
    files["[Content_Types].xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
                                    ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
                                    ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
                                    ' <Default Extension="png" ContentType="image/png"/>\n <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n')
    files["_rels/.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                            ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    files["3D/_rels/3dmodel.model.rels"] = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n' + "".join(
        ' <Relationship Target="/3D/Objects/object_%d.model" Id="rel-%d" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n' % (o[0], o[0]) for o in objs)
        + '</Relationships>\n')
    with zipfile.ZipFile(OUT_3MF, "w", zipfile.ZIP_DEFLATED) as z:
        for n in ("[Content_Types].xml", "_rels/.rels", "3D/3dmodel.model", "3D/_rels/3dmodel.model.rels"):
            z.writestr(n, files.pop(n))
        for n, d in files.items():
            z.writestr(n, d)
    print("wrote", OUT_3MF, "(%d objects on %d plates)" % (len(objs), len(PLATES)))
    for o in objs:
        print("  plate %d  %-34s at (%.1f, %.1f)  size %s" % (o[4], o[2], o[5] - (o[4] - 1) * STRIDE_X, o[6], [round(e, 1) for e in o[3].extents]))
    return objs


def slice_check():
    """Slices every plate headless (copy of the project in a temp folder), writes bambu\\plate_N.gcode and bambu\\slice_report.txt; returns the worst return code."""
    tmp = tempfile.mkdtemp(prefix="bambu_proj_")
    report = []
    try:
        src = os.path.join(tmp, "in.3mf")
        shutil.copyfile(OUT_3MF, src)
        p = subprocess.run([BAMBU_STUDIO_EXE, "--debug", "3", "--slice", "0", "--outputdir", tmp, src], capture_output=True, text=True, timeout=1800)
        res = os.path.join(tmp, "result.json")
        err = re.search(r'"error_string":\s*"([^"]*)"', open(res, encoding="utf-8").read()).group(1) if os.path.exists(res) else "no result.json"
        report.append("slice of all plates: rc=%d %s" % (p.returncode, err))
        for plate, (pname, _) in PLATES.items():
            g = os.path.join(tmp, "plate_%d.gcode" % plate)
            if not os.path.exists(g):
                report.append("plate %d (%s): NO G-CODE" % (plate, pname))
                continue
            time_s, grams, feats, layers = "?", "?", {}, 0
            with open(g, encoding="utf-8", errors="ignore") as fh:
                for line in fh:
                    if line.startswith("; model printing time:"):
                        time_s = line.split(":", 1)[1].strip()
                    elif line.startswith("; total filament weight [g]"):
                        grams = line.split(":", 1)[1].strip()
                    elif line.startswith("; FEATURE: "):
                        k = line[11:].strip()
                        feats[k] = feats.get(k, 0) + 1
                    elif line.startswith("; layer num/total_layer_count:"):
                        layers += 1
            sup = sum(v for k, v in feats.items() if k.startswith("Support"))
            report.append("plate %d (%s): time=%s filament=%s g layers=%d support-blocks=%d floating-shell=%d overhang-wall=%d bridge=%d"
                          % (plate, pname, time_s, grams, layers, sup, feats.get("Floating vertical shell", 0), feats.get("Overhang wall", 0), feats.get("Bridge", 0)))
            shutil.copyfile(g, os.path.join(OUT_DIR, "plate_%d.gcode" % plate))
        worst = abs(p.returncode)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    with open(os.path.join(OUT_DIR, "slice_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(report) + "\n")
    print("\n".join(report))
    return worst


if __name__ == "__main__":
    if "--copies" in sys.argv:
        COPIES = int(sys.argv[sys.argv.index("--copies") + 1])
        PLATES = {1: ("Cable clips DP-M-104-C x %d (AutoProbe interface cables)" % COPIES, [("DP-M-104-C_cable_clip", COPIES)])}
    build()
    sys.exit(0 if "--no-slice" in sys.argv else (0 if slice_check() == 0 else 1))
