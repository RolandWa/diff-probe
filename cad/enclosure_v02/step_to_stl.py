"""step_to_stl.py - converts a STEP/STP file to a binary STL with gmsh (OCC) so that trimesh can read it. Usage: python -B step_to_stl.py in.step out.stl [mesh_size_mm]

PURPOSE
    The KiCad 3D models of the diff-probe board are STEP files; the enclosure builder and the checks need triangle meshes (heights of tall parts, keep-out boxes, connector bodies).
    Method: gmsh OpenCASCADE import, 2D surface mesh with max element size mesh_size_mm (default 0.15), export STL. Faces are tessellated, curvature is approximated by the mesh size.
    Status: 2026-12-18, verified on D_SMB.step (bbox 5.3 x 3.55 x 2.15 mm). State change: writes only the output STL. Exit 0 on success.
"""
import sys

import gmsh

src, dst = sys.argv[1], sys.argv[2]
size = float(sys.argv[3]) if len(sys.argv) > 3 else 0.15    # mm, maximum triangle edge length of the surface mesh (smaller = rounder curves, bigger file)
gmsh.initialize()
gmsh.option.setNumber("General.Terminal", 0)
gmsh.option.setNumber("Mesh.MeshSizeMax", size)
gmsh.option.setNumber("Mesh.MeshSizeMin", size / 4.0)
gmsh.option.setNumber("Mesh.Binary", 1)
gmsh.model.occ.importShapes(src)
gmsh.model.occ.synchronize()
gmsh.model.mesh.generate(2)
gmsh.write(dst)
gmsh.finalize()
print("wrote", dst)
