"""Bikin semua gambar lampiran (PNG) untuk laprak Modul 4."""
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Arc

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", "..", "Module4"))
OUT = os.path.abspath(os.path.join(HERE, "..", "lampiran_gambar"))
TR = os.path.join(HERE, "transkrip")
sys.path.insert(0, MOD)

from fk import Bone, forward_kinematics  # noqa: E402
from ik import solve_two_bone_ik_both  # noqa: E402
from spline import catmull_rom_point, sample_path, load_camera_path  # noqa: E402
import lab_mahasiswa as L  # noqa: E402

plt.rcParams.update({"font.size": 10, "figure.dpi": 150, "axes.grid": True, "grid.alpha": 0.3})
C1, C2, C3, C4 = "#1f6fb4", "#e07b1a", "#2a9d4b", "#c0392b"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def terminal(name, files, title, max_lines=None, skip_middle=None):
    lines = []
    for f in files:
        with open(os.path.join(TR, f), encoding="utf-8") as fh:
            ls = fh.read().rstrip("\n").split("\n")
        if skip_middle and f == skip_middle[0]:
            keep_head, keep_tail = skip_middle[1], skip_middle[2]
            ls = ls[:keep_head] + [f"   ... ({len(ls) - keep_head - keep_tail} baris [ok] lainnya) ..."] + ls[-keep_tail:]
        lines += ls + [""]
    lines = lines[:-1]
    if max_lines:
        lines = lines[:max_lines]
    h = 0.6 + 0.165 * len(lines)
    w = max(len(s) for s in lines) * 0.075 + 0.6
    fig = plt.figure(figsize=(max(w, 6), h))
    fig.patch.set_facecolor("#1e1e1e")
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_facecolor("#1e1e1e")
    ax.text(0.012, 1 - 0.18 / h, title, color="#9cdcfe", family="monospace", fontsize=8.5, va="top", weight="bold")
    for i, s in enumerate(lines):
        col = "#6ee26e" if s.startswith("$") else ("#f0c674" if ("PASSED" in s or "->" in s) else "#e6e6e6")
        ax.text(0.012, 1 - (0.42 + 0.165 * i) / h, s, color=col, family="monospace", fontsize=8, va="top")
    fig.savefig(os.path.join(OUT, name), facecolor=fig.get_facecolor())
    plt.close(fig)


def draw_chain(ax, pts, colors, labels):
    for i in range(len(pts) - 1):
        ax.plot([pts[i][0], pts[i + 1][0]], [pts[i][1], pts[i + 1][1]], color=colors[i], lw=5, solid_capstyle="round")
    for p, lab in zip(pts, labels):
        ax.plot(*p, "o", color="k", ms=6, zorder=5)
        ax.annotate(f"{lab}\n({p[0]:.3f}, {p[1]:.3f})", p, textcoords="offset points", xytext=(8, -4), fontsize=8)


# ---------------- Lampiran A (Tugas Pendahuluan) ----------------
def figA1():
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    pos, _ = forward_kinematics([Bone(3, 30), Bone(2, 60)])
    draw_chain(ax, pos, [C1, C2], ["bahu", "siku", "tangan"])
    ax.add_patch(Arc((0, 0), 1.6, 1.6, theta1=0, theta2=30, color=C1)); ax.text(0.9, 0.18, "30°", color=C1)
    e = pos[1]
    ax.plot([e[0], e[0] + 1.2 * math.cos(math.radians(30))], [e[1], e[1] + 1.2 * math.sin(math.radians(30))], "--", color="gray")
    ax.add_patch(Arc(e, 1.2, 1.2, theta1=30, theta2=90, color=C2)); ax.text(e[0] + 0.35, e[1] + 0.55, "60° (lokal)", color=C2, fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-0.5, 5); ax.set_ylim(-0.5, 4.3)
    ax.set_title("Q1(b): rantai 2-bone, ℓ=(3,2), θ lokal=(30°,60°)")
    save(fig, "A1_fk_tangan.png")


def figA2():
    fig, ax = plt.subplots(figsize=(5.4, 3.8))
    t = (4, 1); th1, th2 = -13.18, 70.53
    pos, _ = forward_kinematics([Bone(3, th1), Bone(2, th2)])
    draw_chain(ax, pos, [C1, C2], ["bahu", "siku", "target"])
    ax.plot([0, t[0]], [0, t[1]], ":", color=C4); ax.text(2.1, 0.25, "d = √17 ≈ 4.123", color=C4, fontsize=8)
    ax.text(0.9, -0.55, "ℓ1 = 3", color=C1); ax.text(3.45, 1.55, "ℓ2 = 2", color=C2)
    ax.set_aspect("equal"); ax.set_xlim(-0.5, 5.6); ax.set_ylim(-1.2, 2.3)
    ax.set_title("Q2(b): segitiga bahu–siku–target (aturan cosinus)")
    save(fig, "A2_ik_segitiga.png")


def figA3():
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    th = [i / 200 * 2 * math.pi for i in range(201)]
    for r, c, lab in [(5, C3, "batas luar ℓ1+ℓ2 = 5"), (1, C4, "batas dalam |ℓ1−ℓ2| = 1")]:
        ax.plot([r * math.cos(a) for a in th], [r * math.sin(a) for a in th], color=c, label=lab)
    ax.fill([5 * math.cos(a) for a in th] + [1 * math.cos(a) for a in th[::-1]],
            [5 * math.sin(a) for a in th] + [1 * math.sin(a) for a in th[::-1]], color=C3, alpha=0.12)
    ax.plot(4, 1, "k*", ms=11, label="(4,1) terjangkau"); ax.plot(6, 0, "rx", ms=9, mew=2, label="(6,0) di luar")
    ax.plot(0.5, 0, "mx", ms=9, mew=2, label="(0.5,0) terlalu dekat")
    ax.set_aspect("equal"); ax.legend(fontsize=7, loc="lower left"); ax.set_xlim(-6.5, 7)
    ax.set_title("Q2(a): ruang kerja lengan 2-bone (anulus)")
    save(fig, "A3_reachability.png")


def figA4():
    pts = [(0, 0), (2, 0), (4, 2), (6, 2), (8, 0)]
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.plot(*zip(*pts), "--o", color="gray", label="piecewise-linear (patah di titik kontrol)")
    s = sample_path(pts, 20)
    ax.plot(*zip(*s), color=C1, lw=2, label="Catmull–Rom (mulus, tetap lewat titik)")
    ax.legend(fontsize=8); ax.set_aspect("equal"); ax.set_ylim(-0.8, 3)
    ax.set_title("Q3(a): linear vs Catmull–Rom pada titik kontrol yang sama")
    save(fig, "A4_spline_vs_linear.png")


def figA5():
    fig, ax = plt.subplots(figsize=(7.2, 3.2)); ax.axis("off"); ax.grid(False)
    boxes = [("Input\n(keyboard,\nmouse)", 0.02), ("Update\nfisika · AI\nanimasi (FK/IK)", 0.22),
             ("Matriks world\ntiap bone =\nM model", 0.44), ("Render\nM→V→P\n(Modul 3)", 0.65), ("Present\n(swap buffer)", 0.84)]
    cols = ["#dde8f5", "#fde3c8", "#fde3c8", "#d6efd9", "#eee"]
    for (txt, x), c in zip(boxes, cols):
        ax.add_patch(FancyBboxPatch((x, 0.35), 0.15, 0.38, boxstyle="round,pad=0.01", fc=c, ec="k"))
        ax.text(x + 0.075, 0.54, txt, ha="center", va="center", fontsize=8)
    for x in [0.17, 0.37, 0.59, 0.80]:
        ax.annotate("", (x + 0.045, 0.54), (x + 0.005, 0.54), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", (0.095, 0.33), (0.915, 0.33), arrowprops=dict(arrowstyle="->", lw=1.2, connectionstyle="arc3,rad=-0.25"))
    ax.text(0.5, 0.0, "diulang tiap frame (±60×/detik) — _process(delta) di Godot", ha="center", fontsize=8)
    ax.text(0.295, 0.80, "FK jalan di sini", ha="center", color=C2, fontsize=8, weight="bold")
    ax.text(0.725, 0.80, "renderer Modul 3 ambil alih", ha="center", color=C3, fontsize=8, weight="bold")
    ax.set_xlim(0, 1); ax.set_ylim(-0.08, 0.9)
    ax.set_title("Q5: alur data game loop real-time")
    save(fig, "A5_game_loop.png")


# ---------------- Lampiran B (Tugas Analisis / hasil praktikum) ----------------
def figB_terminals():
    terminal("B1_terminal_fk_ik.png", ["toolchain.txt", "fk.txt", "ik.txt"], "Terminal — toolchain, fk.py, ik.py")
    terminal("B2_terminal_spline_quat.png", ["spline.txt", "quaternion.txt"], "Terminal — spline.py, quaternion.py")
    terminal("B3_terminal_footslide.png", ["foot_slide_bug.txt"], "Terminal — foot_slide_bug.py (sebelum & sesudah perbaikan)")
    terminal("B4_terminal_tests.png", ["tests.txt"], "Terminal — python tests.py", skip_middle=("tests.txt", 14, 17))
    with open(os.path.join(TR, "lab_mahasiswa.txt"), encoding="utf-8") as fh:
        ls = fh.read().split("\n")
    cut = next(i for i, s in enumerate(ls) if s.startswith("== LAB 2: gimbal"))
    with open(os.path.join(TR, "_lab_a.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(ls[:cut]))
    with open(os.path.join(TR, "_lab_b.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(ls[cut:]))
    terminal("B5_terminal_lab_a.png", ["_lab_a.txt"], "Terminal — lab_mahasiswa.py (bagian 1)")
    terminal("B6_terminal_lab_b.png", ["_lab_b.txt"], "Terminal — lab_mahasiswa.py (bagian 2)")


def figB7():
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.6))
    pos, _ = L.lab1_rantai_2bone()
    draw_chain(axs[0], pos, [C1, C2], ["bahu", "siku", "pergelangan"])
    axs[0].set_title("Lab 1: lengan sendiri 2-bone\nℓ=(25,22) cm, θ=(45°,30°)")
    pos, _ = L.lab2_rantai_3bone()
    draw_chain(axs[1], pos, [C1, C2, C3], ["bahu", "siku", "pergelangan", "ujung telapak"])
    axs[1].set_title("Lab 2: rantai 3-bone\nℓ=(25,22,8) cm, θ=(45°,30°,−15°)")
    for ax in axs:
        ax.set_aspect("equal"); ax.set_xlim(-4, 44); ax.set_ylim(-4, 52); ax.set_xlabel("x (cm)"); ax.set_ylabel("y (cm)")
    save(fig, "B7_fk_lengan_sendiri.png")


def figB8():
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 4.2))
    pos, _ = forward_kinematics([Bone(3, 30), Bone(2, 60)])
    draw_chain(axs[0], pos, [C1, C2], ["bahu", "siku", "tangan"])
    axs[0].set_title("E1: FK lengan acuan (30°, 60°)")
    sol = solve_two_bone_ik_both(3, 2, (4, 1))
    for (k, (t1, t2)), c in zip(sol.items(), [C1, C4]):
        p, _ = forward_kinematics([Bone(3, t1), Bone(2, t2)])
        axs[1].plot(*zip(*p), "-o", color=c, lw=4, label=f"{k}: θ1={t1:.2f}°, θ2={t2:.2f}°")
    axs[1].plot(4, 1, "k*", ms=14, label="target (4,1)")
    axs[1].legend(fontsize=7, loc="lower right"); axs[1].set_title("E2 + perbaikan: IK siku-atas & siku-bawah")
    for ax in axs:
        ax.set_aspect("equal"); ax.set_xlim(-0.5, 5); ax.set_ylim(-1.5, 4.2)
    save(fig, "B8_fk_ik_acuan.png")


def figB9():
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2))
    cps = L.TITIK_KONTROL_SENDIRI
    s = sample_path(cps, 8)
    axs[0].plot(*zip(*cps), "--s", color="gray", label="titik kontrol sendiri")
    axs[0].plot(*zip(*s), ".-", color=C1, label=f"{len(s)} sampel Catmull–Rom")
    q = catmull_rom_point(*cps[:4], 0.5); axs[0].plot(*q, "r*", ms=12, label=f"q(0.5) = ({q[0]:.3f}, {q[1]:.3f})")
    axs[0].legend(fontsize=7); axs[0].set_title("Lab 2: spline dengan titik kontrol sendiri")
    cam = load_camera_path(os.path.join(MOD, "data", "camera_path.json"))
    s = sample_path(cam, 10)
    axs[1].plot([p[0] for p in s], [p[2] for p in s], ".-", color=C1, label="41 sampel jalur kamera")
    axs[1].plot([p[0] for p in cam], [p[2] for p in cam], "s", color=C2, label="5 titik kontrol")
    axs[1].add_patch(plt.Rectangle((-2, -2), 4, 4, color="#b08850", alpha=0.6)); axs[1].text(0, 0, "candi", ha="center", va="center")
    axs[1].set_aspect("equal"); axs[1].set_xlabel("x"); axs[1].set_ylabel("z"); axs[1].legend(fontsize=7, loc="lower center")
    axs[1].set_title("camera_path.json (tampak atas, tinggi y = 3)")
    save(fig, "B9_spline.png")


def figB10():
    g = L.gimbal_alt_order()
    items = [("RzRyRx (modul)\nyaw=90", g["awal_yaw90_pair1"]), ("RzRyRx (modul)\nroll=90", g["awal_roll90_pair1"]),
             ("RxRzRy (alternatif)\nroll=90", g["alt_roll90_pair1"]), ("RxRzRy (alternatif)\nyaw=90", g["alt_yaw90_pair1"])]
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    vals = [max(v, 1e-18) for _, v in items]
    ax.bar([k for k, _ in items], vals, color=[C3 if v < 1e-9 else C4 for v in vals])
    ax.set_yscale("log"); ax.set_ylabel("max |M_a − M_b| (skala log)")
    for i, v in enumerate(vals):
        ax.text(i, v * 2, f"{v:.2e}\n{'TERKUNCI' if v < 1e-9 else 'tidak terkunci'}", ha="center", fontsize=8)
    ax.set_ylim(1e-18, 10)
    ax.set_title("Bukti numerik gimbal lock: selisih matriks dua kombinasi sudut berbeda")
    save(fig, "B10_gimbal_lock.png")


def figB11():
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    t = [i * 0.1 for i in range(51)]
    axs[0].plot(t, [1.5 * x for x in t], color=C4, label="root (bug, 1.5 m/s)")
    axs[0].plot(t, [1.0 * x for x in t], color=C3, lw=3, label="langkah animasi (1.0 m/s)")
    axs[0].plot(t, [1.0 * x for x in t], "--", color="k", label="root (fix, 1.0 m/s)")
    axs[0].fill_between(t, [x for x in t], [1.5 * x for x in t], color=C4, alpha=0.15)
    axs[0].text(3.3, 3.9, "celah = 0.5·t\n(2.5 m di t=5)", color=C4, fontsize=8)
    axs[0].set_xlabel("t (s)"); axs[0].set_ylabel("jarak (m)"); axs[0].legend(fontsize=7); axs[0].set_title("foot_slide_bug.py: sebelum vs sesudah")
    a = L.foot_slide_stride_berubah(ikut_kurva=False); b = L.foot_slide_stride_berubah(ikut_kurva=True)
    axs[1].plot([x for x, _ in a], [y for _, y in a], "-o", color=C4, ms=3, label="speed konstan 1.0 m/s")
    axs[1].plot([x for x, _ in b], [y for _, y in b], "-o", color=C3, ms=3, label="speed = stride(t)·cycle_rate")
    axs[1].axvline(2.5, color="gray", ls=":"); axs[1].text(2.55, -0.9, "stride 1.0→1.4 m", fontsize=8)
    axs[1].set_xlabel("t (s)"); axs[1].set_ylabel("celah foot-slide (m)"); axs[1].legend(fontsize=7)
    axs[1].set_title("Perbaikan lanjutan: stride berubah di tengah jalan")
    save(fig, "B11_foot_slide.png")


def figB12():
    a = L.drift_norm(renorm_every=0, catat_tiap=5000); b = L.drift_norm(renorm_every=100, catat_tiap=5000)
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.semilogy([k for k, _ in a[1:]], [v for _, v in a[1:]], "-o", ms=3, color=C4, label="tanpa renormalisasi")
    ax.semilogy([k for k, _ in b[1:]], [max(v, 1e-12) for _, v in b[1:]], "-o", ms=3, color=C3, label="renormalisasi tiap 100 langkah")
    ax.set_xlabel("jumlah perkalian quaternion (float32)"); ax.set_ylabel("| ‖q‖ − 1 |"); ax.legend(fontsize=8)
    ax.set_title("Drift norm quaternion")
    save(fig, "B12_drift_quaternion.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in [figA1, figA2, figA3, figA4, figA5, figB_terminals, figB7, figB8, figB9, figB10, figB11, figB12]:
        f()
    print("\n".join(sorted(os.listdir(OUT))))
