"""Bangun lampiran HTML lalu cetak semua HTML ke PDF dengan Chrome headless."""
import os, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent
IMG = OUT / "lampiran_gambar"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

LAMP_A = [
    ("A1_fk_tangan.png", "Diagram rantai 2-bone Q1(b): ℓ = (3, 2), θ lokal = (30°, 60°); siku (2,598; 1,500), tangan (2,598; 3,500)."),
    ("A2_ik_segitiga.png", "Segitiga bahu–siku–target untuk aturan cosinus Q2(b), target (4,1), d = √17."),
    ("A3_reachability.png", "Ruang kerja lengan 2-bone (anulus 1 ≤ d ≤ 5) untuk syarat reachability Q2(a)."),
    ("A4_spline_vs_linear.png", "Jalur piecewise-linear vs Catmull–Rom pada titik kontrol yang sama (Q3a)."),
    ("A5_game_loop.png", "Alur data game loop real-time: posisi FK dan posisi renderer Modul 3 (Q5)."),
]
LAMP_B = [
    ("B1_terminal_fk_ik.png", "Transkrip toolchain, fk.py (E1), dan ik.py (E2)."),
    ("B2_terminal_spline_quat.png", "Transkrip spline.py (E3) dan quaternion.py (E4 + bukti gimbal lock)."),
    ("B3_terminal_footslide.png", "Transkrip foot_slide_bug.py: celah sebelum (2,50 m) dan sesudah perbaikan (0,00 m)."),
    ("B4_terminal_tests.png", "Transkrip python tests.py: ALL CHECKS PASSED (53 ok)."),
    ("B5_terminal_lab_a.png", "Transkrip lab_mahasiswa.py bagian 1: rantai lengan sendiri, rantai 3-bone, IK dua solusi, spline sendiri."),
    ("B6_terminal_lab_b.png", "Transkrip lab_mahasiswa.py bagian 2: gimbal lock urutan RxRzRy, drift norm quaternion, foot-slide stride berubah."),
    ("B7_fk_lengan_sendiri.png", "Plot FK lengan sendiri: 2-bone (Lab 1) dan 3-bone (Lab 2)."),
    ("B8_fk_ik_acuan.png", "FK lengan acuan E1 dan IK E2 dengan solusi siku-atas & siku-bawah."),
    ("B9_spline.png", "Spline Catmull–Rom titik kontrol sendiri dan jalur kamera camera_path.json (tampak atas)."),
    ("B10_gimbal_lock.png", "Bukti numerik gimbal lock untuk urutan RzRyRx dan RxRzRy (skala log)."),
    ("B11_foot_slide.png", "Grafik foot-slide: sebelum vs sesudah perbaikan, dan uji stride yang berubah di t = 2,5 s."),
    ("B12_drift_quaternion.png", "Drift norm quaternion float32 tanpa dan dengan renormalisasi."),
    ("B13_terminal_godot.png", "Transkrip verifikasi di Godot 4.7.2 (tools/verify_lab.gd): FK/IK, slerp, urutan Euler, uji prediksi, run scene."),
    ("G1_overview.png", "Scene Godot dari OverviewCamera: candi, lengan FK/IK, MyArm3Bone, walker, kubus gimbal."),
    ("G2_path_camera.png", "Tampilan PathCamera yang mengikuti spline Catmull–Rom dan selalu menghadap candi."),
    ("G3_arm_fk.png", "Lengan 2-bone Godot pada pose FK (30°, 60°): bone oranye tegak lurus seperti hitungan tangan."),
    ("G4_arm_ik.png", "Lengan 2-bone Godot pada pose IK (−13,18°; 70,53°) menuju target (4,1) (bola putih)."),
    ("G5_my_arm_3bone.png", "Rig sendiri MyArm3Bone (lengan 25/22/8 cm), label ujung telapak = (2,737; 4,586) unit = (27,37; 45,86) cm."),
    ("G6_gimbal_t0.png", "Demo gimbal (setelah perbaikan) saat t = 0: Euler pitch = 90°, yaw = 0°, roll = −10°."),
    ("G7_gimbal_t1.png", "Demo gimbal saat t = 1,3 s: yaw/roll berubah tetapi kubus merah (Euler) tetap sama; kubus biru (slerp) berputar."),
    ("G8_walker_bug.png", "Walker dengan bug (1,5 m/s): marker footfall merah tertinggal di belakang badan."),
    ("G9_walker_fixed.png", "Walker setelah sync_speed_to_stride (1,0 m/s): marker hijau tepat di bawah kaki."),
    ("B14_terminal_build.png", "Transkrip ekspor build Web & Windows, uji jalan build Windows (exit 0), dan console build Web di Chrome."),
    ("G10_web_build.png", "Build Web berjalan di Chrome (WebGL 2.0, renderer Compatibility)."),
    ("B15_terminal_clean_clone.png", "Transkrip clone bersih dari GitHub: tests.py hijau (53 ok), import & verifikasi Godot tanpa error."),
]

HEAD = '<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>{t}</title><link rel="stylesheet" href="style.css"></head><body>'


def lampiran(fname, title, sub, items, prefix, per_page=2):
    h = [HEAD.format(t=title), f"<h1>{title}</h1>", f'<p class="sub">{sub}</p>']
    for i, (img, cap) in enumerate(items, 1):
        if i > 1 and (i - 1) % per_page == 0:
            h.append('<div class="pb"></div>')
        src = (IMG / img).as_uri()
        h.append(f'<div class="fig"><img src="{src}"><div class="cap"><b>Gambar {prefix}.{i}</b> – {cap}</div></div>')
    h.append("</body></html>")
    (HERE / fname).write_text("\n".join(h), encoding="utf-8")


lampiran("lampiran_pendahuluan.html", "LAMPIRAN A – Tugas Pendahuluan Modul 4",
         "Gambar pendukung Laporan Tugas Pendahuluan (Animasi, Kinematika &amp; Game Engine)", LAMP_A, "A")
lampiran("lampiran_analisis.html", "LAMPIRAN B – Hasil Praktikum Modul 4",
         "Screenshot, grafik, dan transkrip terminal untuk Laporan Tugas Analisis", LAMP_B, "B")

JOBS = [
    ("pendahuluan.html", "1_Laprak_Tugas_Pendahuluan_Modul4.pdf"),
    ("lampiran_pendahuluan.html", "2_Lampiran_A_Tugas_Pendahuluan_Modul4.pdf"),
    ("analisis.html", "3_Laprak_Tugas_Analisis_Modul4.pdf"),
    ("lampiran_analisis.html", "4_Lampiran_B_Hasil_Praktikum_Modul4.pdf"),
]
for src, dst in JOBS:
    out = OUT / dst
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--allow-file-access-from-files", f"--print-to-pdf={out}", (HERE / src).as_uri()],
                   check=True, capture_output=True)
    print(dst, out.stat().st_size)
