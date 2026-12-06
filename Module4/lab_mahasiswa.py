"""Kegiatan Lab Modul 4 -- bagian mahasiswa (Lab 1 & Lab 2).

Semua pakai standard library saja (math), memanggil fk.py / ik.py /
spline.py / quaternion.py / foot_slide_bug.py yang sudah ada.

Jalankan:  python lab_mahasiswa.py
"""
from __future__ import annotations

import math

from fk import Bone, forward_kinematics
from ik import solve_two_bone_ik, solve_two_bone_ik_both, UnreachableTarget
from spline import catmull_rom_point, sample_path
from quaternion import euler_xyz_to_matrix, quat_from_axis_angle
from foot_slide_bug import STRIDE_PER_CYCLE, CYCLE_RATE

# ---------------------------------------------------------------------------
# Lab 1 -- rantai sendiri: lengan kanan (bahu -> siku -> pergelangan -> ujung telapak)
# Panjang dalam cm, sudut lokal dalam derajat (relatif ke link induk).
# ---------------------------------------------------------------------------
# Diukur sendiri: bahu -> pergelangan = 47 cm (lengan atas 25 + lengan bawah 22),
# bahu -> ujung telapak = 55 cm  => telapak 8 cm.
LENGAN_ATAS = 25.0     # bahu -> siku
LENGAN_BAWAH = 22.0    # siku -> pergelangan (47 - 25)
TELAPAK = 8.0          # pergelangan -> ujung telapak (55 - 47)
POSE = (45.0, 30.0, -15.0)   # bahu, siku, pergelangan


def lab1_rantai_2bone():
    return forward_kinematics([Bone(LENGAN_ATAS, POSE[0]), Bone(LENGAN_BAWAH, POSE[1])])


def lab2_rantai_3bone():
    return forward_kinematics([Bone(LENGAN_ATAS, POSE[0]),
                               Bone(LENGAN_BAWAH, POSE[1]),
                               Bone(TELAPAK, POSE[2])])


# ---------------------------------------------------------------------------
# Lab 2 -- spline dengan titik kontrol sendiri (bukan camera_path.json)
# ---------------------------------------------------------------------------
TITIK_KONTROL_SENDIRI = [(0.0, 0.0), (3.0, 4.0), (7.0, 3.0), (10.0, 6.0), (13.0, 2.0)]


# ---------------------------------------------------------------------------
# Lab 2 -- urutan Euler alternatif: M = Rx(pitch) Rz(roll) Ry(yaw)
# (yaw diterapkan duluan, lalu roll, lalu pitch). Sumbu tengahnya Z (roll).
# ---------------------------------------------------------------------------
def _rx(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[1, 0, 0], [0, c, -s], [0, s, c]]


def _ry(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[c, 0, s], [0, 1, 0], [-s, 0, c]]


def _rz(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def euler_alt_matrix(pitch, yaw, roll):
    """Urutan alternatif RxRzRy."""
    return _mm(_mm(_rx(pitch), _rz(roll)), _ry(yaw))


def max_diff(m1, m2):
    return max(abs(m1[i][j] - m2[i][j]) for i in range(3) for j in range(3))


def gimbal_alt_order():
    hasil = {}
    # (1) urutan alternatif, roll = 90 : variasi (pitch, yaw) dengan pitch - yaw = 10
    a = euler_alt_matrix(20, 10, 90)
    hasil["alt_roll90_pair1"] = max_diff(a, euler_alt_matrix(15, 5, 90))
    hasil["alt_roll90_pair2"] = max_diff(a, euler_alt_matrix(10, 0, 90))
    # (2) urutan alternatif, yaw = 90 : pasangan modul (pitch - roll = 10) -> TIDAK terkunci
    b = euler_alt_matrix(20, 90, 10)
    hasil["alt_yaw90_pair1"] = max_diff(b, euler_alt_matrix(15, 90, 5))
    hasil["alt_yaw90_pair2"] = max_diff(b, euler_alt_matrix(10, 90, 0))
    # (3) urutan awal modul (RzRyRx), roll = 90 : pasangan pitch - yaw = 10 -> TIDAK terkunci
    c = euler_xyz_to_matrix(20, 10, 90)
    hasil["awal_roll90_pair1"] = max_diff(c, euler_xyz_to_matrix(15, 5, 90))
    # (4) urutan awal modul, yaw = 90 : terkunci (bukti modul)
    d = euler_xyz_to_matrix(20, 90, 10)
    hasil["awal_yaw90_pair1"] = max_diff(d, euler_xyz_to_matrix(15, 90, 5))
    return hasil


# ---------------------------------------------------------------------------
# Lab 2 item 4 -- drift norm quaternion tanpa / dengan renormalisasi
# (simulasi presisi float32 supaya drift-nya kelihatan)
# ---------------------------------------------------------------------------
def _f32(x):
    import struct
    return struct.unpack("f", struct.pack("f", x))[0]


def quat_mul32(a, b):
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return tuple(_f32(v) for v in (
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
    ))


def drift_norm(n_steps=100_000, renorm_every=0, catat_tiap=10_000):
    dq = tuple(_f32(c) for c in quat_from_axis_angle((1, 2, 3), 0.7))
    q = (1.0, 0.0, 0.0, 0.0)
    log = [(0, 0.0)]
    for k in range(1, n_steps + 1):
        q = quat_mul32(q, dq)
        if renorm_every and k % renorm_every == 0:
            n = math.sqrt(sum(c * c for c in q))
            q = tuple(_f32(c / n) for c in q)
        if k % catat_tiap == 0:
            log.append((k, abs(math.sqrt(sum(c * c for c in q)) - 1.0)))
    return log


# ---------------------------------------------------------------------------
# Lab 2 item 2 + 4 -- foot-slide: kecepatan dibaca dari "kurva animasi"
# (panjang stride berubah di tengah jalan pada t = 2.5 s)
# ---------------------------------------------------------------------------
def stride_kurva(t):
    return 1.0 if t < 2.5 else 1.4


def foot_slide_stride_berubah(t_end=5.0, dt=0.01, ikut_kurva=True):
    root = anim = 0.0
    out = []
    n = int(round(t_end / dt))
    for i in range(n + 1):
        t = i * dt
        if i % 50 == 0:
            out.append((t, root - anim))
        stride = stride_kurva(t)
        speed = stride * CYCLE_RATE if ikut_kurva else STRIDE_PER_CYCLE * CYCLE_RATE
        root += speed * dt
        anim += stride * CYCLE_RATE * dt
    return out


if __name__ == "__main__":
    print("== LAB 1: rantai lengan sendiri (cm) ==")
    pos, ang = lab1_rantai_2bone()
    for nama, p, a in zip(["siku", "pergelangan"], pos[1:], ang):
        print(f"  {nama:12s} = ({p[0]:.3f}, {p[1]:.3f})   sudut global = {a:.1f} deg")

    print("\n== LAB 2: rantai 3-bone (cm) ==")
    pos, ang = lab2_rantai_3bone()
    for nama, p, a in zip(["siku", "pergelangan", "ujung telapak"], pos[1:], ang):
        print(f"  {nama:12s} = ({p[0]:.3f}, {p[1]:.3f})   sudut global = {a:.1f} deg")

    print("\n== LAB 2: IK dua solusi (target (4,1), panjang 3 & 2) ==")
    sol = solve_two_bone_ik_both(3.0, 2.0, (4.0, 1.0))
    for k, (t1, t2) in sol.items():
        hand = forward_kinematics([Bone(3.0, t1), Bone(2.0, t2)])[0][-1]
        err = math.hypot(hand[0] - 4.0, hand[1] - 1.0)
        print(f"  {k:10s}: theta1 = {t1:7.2f} deg, theta2 = {t2:7.2f} deg -> FK = ({hand[0]:.3f}, {hand[1]:.3f}), error = {err:.1e}")
    try:
        solve_two_bone_ik(3.0, 2.0, (6.0, 0.0))
    except UnreachableTarget as e:
        print(f"  target (6,0): UnreachableTarget -> {e}")

    print("\n== LAB 2: spline titik kontrol sendiri ==")
    print(f"  titik kontrol = {TITIK_KONTROL_SENDIRI}")
    p0, p1, p2, p3 = TITIK_KONTROL_SENDIRI[:4]
    q = catmull_rom_point(p0, p1, p2, p3, 0.5)
    print(f"  q(0.5) segmen P1->P2 = ({q[0]:.3f}, {q[1]:.3f})")
    path = sample_path(TITIK_KONTROL_SENDIRI, samples_per_segment=8)
    print(f"  {len(TITIK_KONTROL_SENDIRI)} titik kontrol -> {len(path)} titik sampel")
    for i in range(0, len(path), 4):
        print(f"    s{i:02d} = ({path[i][0]:6.3f}, {path[i][1]:6.3f})")
    if (len(path) - 1) % 4:
        print(f"    s{len(path)-1:02d} = ({path[-1][0]:6.3f}, {path[-1][1]:6.3f})")

    print("\n== LAB 2: gimbal lock urutan alternatif M = Rx(pitch) Rz(roll) Ry(yaw) ==")
    g = gimbal_alt_order()
    print(f"  alt, roll=90 : max|M(20,10,90)-M(15,5,90)| = {g['alt_roll90_pair1']:.2e}  (pitch-yaw=10)")
    print(f"  alt, roll=90 : max|M(20,10,90)-M(10,0,90)| = {g['alt_roll90_pair2']:.2e}")
    print(f"  alt, yaw=90  : max|M(20,90,10)-M(15,90,5)| = {g['alt_yaw90_pair1']:.2e}  <- tidak terkunci")
    print(f"  alt, yaw=90  : max|M(20,90,10)-M(10,90,0)| = {g['alt_yaw90_pair2']:.2e}  <- tidak terkunci")
    print(f"  awal, roll=90: max|M(20,10,90)-M(15,5,90)| = {g['awal_roll90_pair1']:.2e}  <- tidak terkunci")
    print(f"  awal, yaw=90 : max|M(20,90,10)-M(15,90,5)| = {g['awal_yaw90_pair1']:.2e}  <- terkunci (bukti modul)")
    print("  -> urutan RxRzRy terkunci di ROLL (sumbu tengah Z), bukan di yaw")

    print("\n== LAB 2: drift norm quaternion (float32, 100000 perkalian) ==")
    tanpa = drift_norm(renorm_every=0)
    dengan = drift_norm(renorm_every=100)
    for (k, a), (_, b) in zip(tanpa, dengan):
        print(f"  langkah {k:6d}: |norm-1| tanpa renorm = {a:.2e}   renorm tiap 100 = {b:.2e}")

    print("\n== LAB 2: foot-slide, rumus kecepatan & stride berubah di t=2.5 s ==")
    print(f"  scripted_speed yang benar = stride_per_cycle x cycle_rate = {STRIDE_PER_CYCLE} x {CYCLE_RATE} = {STRIDE_PER_CYCLE*CYCLE_RATE} m/s")
    a = foot_slide_stride_berubah(ikut_kurva=False)
    b = foot_slide_stride_berubah(ikut_kurva=True)
    for (t, ga), (_, gb) in zip(a, b):
        print(f"  t={t:3.1f}s  gap (speed konstan 1.0) = {ga:+.3f} m   gap (speed ikut kurva) = {gb:+.3f} m")
