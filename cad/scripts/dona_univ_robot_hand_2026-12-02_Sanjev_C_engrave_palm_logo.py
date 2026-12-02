r"""Engrave the Robot Hand logo into the palm cover (cad/stl/01_palm_top_clean.stl).

The palm cover started from an InMoov part whose original engraving was smoothed away. This puts
our logo (hand + "Robot Hand") in the same place, as a recess that follows the curved top surface.

What it does
  1. Reads the logo picture and turns the hand and the lettering into solid shapes (the orange
     disc and the background are left out).
  2. Measures the height of the cover's top surface under the logo area with rays.
  3. Builds a cutter whose bottom sits DEPTH mm below that surface, and subtracts it from the cover.
  4. Writes a new STL. The input file is not changed.

Needs:  pip install numpy scipy opencv-python shapely trimesh manifold3d mapbox-earcut rtree

Run from the repo root:
    python cad\scripts\dona_univ_robot_hand_2026-12-02_Sanjev_C_engrave_palm_logo.py

Layout: the logo reads along the hand, from the wrist end (-Y) to the finger end (+Y), with the top of
the letters towards -X. Change ROTATE_DEG / CENTER below if you want it otherwise.
"""
import argparse
from pathlib import Path

import cv2
import manifold3d as mf
import numpy as np
import trimesh
from scipy import ndimage as ndi
from scipy.interpolate import RegularGridInterpolator
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--stl", type=Path, default=ROOT / "cad/stl/01_palm_top_clean.stl")
ap.add_argument("--logo", type=Path, default=ROOT / "assets/Robot_Hand_Logo.png")
ap.add_argument("--out", type=Path, default=ROOT / "cad/stl/01_palm_top_logo.stl")
ap.add_argument("--depth", type=float, default=0.6, help="engraving depth in mm (3 layers at 0.2)")
ap.add_argument("--length", type=float, default=66.0, help="length of the whole logo along the hand, mm")
ap.add_argument("--cx", type=float, default=-5.0, help="logo centre X on the cover, mm")
ap.add_argument("--cy", type=float, default=-11.0, help="logo centre Y on the cover, mm")
ap.add_argument("--preview", type=Path, default=None, help="optional PNG of the engraved area")
args = ap.parse_args()
ROTATE_DEG = 90.0            # 90 = reads from -Y (wrist) towards +Y (fingers)

# ---- 1. logo picture -> solid shapes -------------------------------------------------------
img = cv2.imread(str(args.logo))
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(float)
H, W, _ = rgb.shape
bg = np.median(rgb[5:40, 5:40].reshape(-1, 3), axis=0)           # cream background
disc = np.median(rgb[int(H * .41):int(H * .46), int(W * .05):int(W * .06)].reshape(-1, 3), axis=0)  # orange disc
not_bg = np.linalg.norm(rgb - bg, axis=2) > 38
not_disc = np.linalg.norm(rgb - disc, axis=2) > 38
icon_x1 = int(W * 0.402)                                          # the hand ends where the lettering starts
icon = not_bg & not_disc
icon[:, icon_x1:] = False
icon = ndi.binary_fill_holes(ndi.binary_closing(icon, iterations=2))
lab, n = ndi.label(icon)
icon = lab == (np.argmax(ndi.sum(icon, lab, range(1, n + 1))) + 1)
icon = ndi.binary_opening(icon, iterations=2)
text = rgb.sum(axis=2) < 200                                      # black lettering
text[:, :icon_x1 - 15] = False
mask = (icon | text).astype(np.uint8)

contours, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
ys, xs = np.where(mask)
px_cx, px_cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
scale = args.length / (xs.max() - xs.min())                      # mm per picture pixel
th = np.radians(ROTATE_DEG)
rot = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])


def to_part(c):
    pts = c.reshape(-1, 2).astype(float)
    pts = cv2.approxPolyDP(pts.astype(np.float32).reshape(-1, 1, 2), 0.8, True).reshape(-1, 2)
    uv = np.column_stack([(pts[:, 0] - px_cx) * scale, -(pts[:, 1] - px_cy) * scale])   # u right, v up
    xy = uv @ rot.T
    return xy + [args.cx, args.cy]


polys = []
for i, c in enumerate(contours):
    if hier[0][i][3] != -1 or len(c) < 8:
        continue                                                 # holes are added to their parent below
    holes = [to_part(contours[j]) for j in range(len(contours)) if hier[0][j][3] == i and len(contours[j]) >= 8]
    p = Polygon(to_part(c), holes).buffer(0)
    if p.area > 0.15:                                            # drop specks smaller than 0.15 mm2
        polys.append(p)
logo = unary_union(polys).buffer(0.2, join_style=2).buffer(-0.2, join_style=2)   # close gaps under 0.4 mm: they print as slivers
print(f"logo: {len(polys)} shapes, area {logo.area:.1f} mm2, bounds {np.round(logo.bounds, 2)}")

# ---- 2. height of the cover surface under the logo ---------------------------------------
mesh = trimesh.load(args.stl, force="mesh")
bodies = mesh.split(only_watertight=False)
x0, y0, x1, y1 = logo.bounds
step = 0.2
gx = np.arange(x0 - 2, x1 + 2 + step, step)
gy = np.arange(y0 - 2, y1 + 2 + step, step)
GX, GY = np.meshgrid(gx, gy)
body = None
for b in bodies:
    hit = trimesh.ray.ray_triangle.RayMeshIntersector(b).intersects_any(
        [[args.cx, args.cy, 60.0]], [[0, 0, -1]])
    if hit[0]:
        body = b
        break
assert body is not None, "no cover body found under the logo centre"
origins = np.column_stack([GX.ravel(), GY.ravel(), np.full(GX.size, 60.0)])
loc, ray_i, _ = trimesh.ray.ray_triangle.RayMeshIntersector(body).intersects_location(
    origins, np.tile([0, 0, -1.0], (len(origins), 1)), multiple_hits=True)
Z = np.full(GX.size, -1e9)
np.maximum.at(Z, ray_i, loc[:, 2])
Z[Z < -1e8] = np.nan
Z = Z.reshape(GX.shape)
if np.isnan(Z).any():
    idx = ndi.distance_transform_edt(np.isnan(Z), return_distances=False, return_indices=True)
    Z = Z[tuple(idx)]
surface = RegularGridInterpolator((gy, gx), Z, bounds_error=False, fill_value=None)
print(f"surface under the logo: z {np.nanmin(Z):.2f} to {np.nanmax(Z):.2f} mm")

# ---- 3. cutter that follows the surface, subtract ------------------------------------------
CUT_H = 4.0
cutters = []
geoms = list(logo.geoms) if hasattr(logo, "geoms") else [logo]
for g in geoms:
    prism = trimesh.creation.extrude_polygon(g, height=CUT_H)
    prism.merge_vertices()
    m = mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(prism.vertices, dtype=np.float32),
                            tri_verts=np.ascontiguousarray(prism.faces, dtype=np.uint32)))
    m = m.refine_to_length(0.3)
    mm = m.to_mesh()
    V = np.asarray(mm.vert_properties, float)[:, :3].copy()
    V[:, 2] = surface(np.column_stack([V[:, 1], V[:, 0]])) - args.depth + V[:, 2]
    cutters.append(mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(V, dtype=np.float32),
                                       tri_verts=np.array(mm.tri_verts, dtype=np.uint32, order="C"))))
cutter = mf.Manifold.batch_boolean(cutters, mf.OpType.Add)
base = mf.Manifold(mf.Mesh(vert_properties=np.ascontiguousarray(body.vertices, dtype=np.float32),
                           tri_verts=np.ascontiguousarray(body.faces, dtype=np.uint32)))
engraved = base - cutter
em = engraved.to_mesh()
new_body = trimesh.Trimesh(np.asarray(em.vert_properties, float)[:, :3], np.asarray(em.tri_verts), process=False)

parts = [b for b in bodies if b is not body] + [new_body]
final = trimesh.util.concatenate(parts)
args.out.parent.mkdir(parents=True, exist_ok=True)
final.export(args.out)
removed = base.volume() - engraved.volume()
print(f"removed {removed:.1f} mm3 (logo area x depth = {logo.area * args.depth:.1f}); "
      f"cover watertight: {new_body.is_watertight}")
print("extents", np.round(final.extents, 2), "-> wrote", args.out)

if args.preview:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sec = new_body.section(plane_origin=[args.cx, 0, 0], plane_normal=[1, 0, 0])
    fig, ax = plt.subplots(2, 1, figsize=(10, 9))
    sel = (new_body.triangles_center[:, 2] > 3) & (new_body.face_normals[:, 2] > 0.2)
    ax[0].tripcolor(new_body.vertices[:, 0], new_body.vertices[:, 1], new_body.faces[sel],
                    facecolors=(new_body.triangles_center[sel, 2]), cmap="gray")
    ax[0].set_xlim(x0 - 3, x1 + 3); ax[0].set_ylim(y0 - 3, y1 + 3); ax[0].set_aspect("equal")
    ax[0].set_title("top view of the engraved area")
    if sec is not None:
        for e in sec.entities:
            p = sec.vertices[e.points]
            ax[1].plot(p[:, 1], p[:, 2], "k", lw=1)
    ax[1].set_xlim(y0 - 3, y1 + 3); ax[1].set_aspect("equal")
    ax[1].set_ylim(np.nanmin(Z) - 3, np.nanmax(Z) + 2); ax[1].set_title(f"side section at x = {args.cx} mm")
    fig.savefig(args.preview, dpi=110, bbox_inches="tight")
