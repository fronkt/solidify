"""Render the dendrite of the illustration run (scripts/research/quant3d-illustration.mjs) for the graphical abstract.

The run simulates one octant (mirror planes x = 0, y = 0, z = 0). The psi = 0.5 isosurface of the stored phase is
extracted with marching cubes and reflected across the x and y mirror planes (mode "tip", the +z arm around its
axis) or across all three (mode "crystal"). Illustration only; no number in the paper comes from this script.

    python paper/cms/scripts/render_dendrite.py D:/solidify/cms-illustration out.png [tip|crystal]
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402
from skimage.measure import marching_cubes  # noqa: E402


def load(folder):
    meta = json.load(open(os.path.join(folder, "illustration-meta.json"), encoding="utf-8"))
    nx, ny, nz = meta["field"]["dims"]
    psi = np.fromfile(os.path.join(folder, meta["field"]["file"]), dtype=np.uint8).reshape(nz, ny, nx)
    return meta, psi


def surface(psi, dx, step=2, zrange=None):
    vol = psi if zrange is None else psi[zrange[0]:zrange[1]]
    vol = vol.astype(np.float32)
    if zrange is not None:  # close the cut base with an empty slab so the surface is not open
        vol = np.concatenate([np.zeros((1,) + vol.shape[1:], np.float32), vol])
    verts, faces, _, _ = marching_cubes(vol, level=127.5, step_size=step, allow_degenerate=False)
    if zrange is not None:
        verts[:, 0] -= 1
    v = verts[:, ::-1] * dx  # (z, y, x) index -> (x, y, z) in W0
    if zrange is not None:
        v[:, 2] += zrange[0] * dx
    return v, faces


def mirrored(v, f, axes):
    """Reflect the mesh across x = 0 / y = 0 / z = 0 for every combination of the given axes."""
    vs, fs, n = [], [], 0
    combos = [()]
    for a in axes:
        combos = combos + [c + (a,) for c in combos]
    for c in combos:
        w = v.copy()
        for a in c:
            w[:, a] *= -1
        g = f[:, ::-1] if len(c) % 2 else f  # keep outward orientation
        vs.append(w); fs.append(g + n); n += len(w)
    return np.vstack(vs), np.vstack(fs)


def draw(ax, v, f, light=(0.4, -0.6, 0.7), base=(0.16, 0.45, 0.85), bands=None):
    """Lambert shading; bands = (tip, step): faint alternating bands of constant depth below the tip."""
    tri = v[f]
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    L = np.array(light) / np.linalg.norm(light)
    lam = np.clip(nrm @ L, 0, 1)
    shade = 0.35 + 0.65 * lam
    if bands is not None:
        depth = (bands[0] - tri[:, :, 2].mean(axis=1)) / bands[1]
        shade = shade * np.where(np.floor(depth).astype(int) % 2 == 0, 1.0, 0.86)
    col = np.clip(np.outer(shade, base) + 0.25 * lam[:, None] ** 8, 0, 1)
    pc = Poly3DCollection(tri, facecolors=col, edgecolors="none", linewidths=0)
    ax.add_collection3d(pc)


def main():
    folder, out = sys.argv[1], sys.argv[2]
    mode = sys.argv[3] if len(sys.argv) > 3 else "tip"
    meta, psi = load(folder)
    dx = meta["field"]["dx"]; tip = meta["terminal"]["tip"]; rho = meta["terminal"]["rho"]
    if mode == "tip":
        depth = float(os.environ.get("DEPTH", 8.5)) * rho  # the +z arm above its growth-transient collar (11-13 tip radii down)
        z0 = max(0, int((tip - depth) / dx)); z1 = min(psi.shape[0], int((tip + 2 * rho) / dx))
        v, f = surface(psi, dx, step=1, zrange=(z0, z1))
        v, f = mirrored(v, f, axes=(0, 1))
        span = [tip - depth, tip + rho]
        lim = 1.15 * max(np.abs(v[:, 0]).max(), np.abs(v[:, 1]).max())
    elif mode == "half":
        # upper half crystal: the +z arm and the four horizontal arms, cut at CUT W0 (before they meet the box
        # walls) with closed ends; mirrored across x = 0 and y = 0
        cut = float(os.environ.get("CUT", 170))
        n = int(cut / dx)
        vol = psi[:, :n, :n].astype(np.float32)
        vol = np.pad(vol, ((0, 1), (0, 1), (0, 1)))  # empty slabs close the cuts
        verts, faces, _, _ = marching_cubes(vol, level=127.5, step_size=2, allow_degenerate=False)
        v = verts[:, ::-1] * dx; f = faces
        v, f = mirrored(v, f, axes=(0, 1))
        lim = cut; span = [0, tip + rho]
    else:
        v, f = surface(psi, dx, step=2)
        v, f = mirrored(v, f, axes=(0, 1, 2))
        lim = np.abs(v).max(); span = [-lim, lim]
    fig = plt.figure(figsize=(4, 5))
    ax = fig.add_subplot(projection="3d")
    draw(ax, v, f, bands=(tip, rho) if mode == "tip" else None)
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(*span)
    ax.set_box_aspect((2 * lim, 2 * lim, span[1] - span[0]))
    ax.view_init(elev=float(os.environ.get("ELEV", 12)), azim=float(os.environ.get("AZIM", -50)))
    ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(out, dpi=300, transparent=False, facecolor="white")
    print(f"rendered {len(f)} triangles -> {out}")


if __name__ == "__main__":
    main()
