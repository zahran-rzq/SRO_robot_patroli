# Log mapping (gmapping + mission_manager, turtlebot3_house, Gazebo headless)

Robot spawn (-3, 1). Peta disimpan 0.05 m/piksel, 384x384, origin (-10, -10).
Bag: bags/mapping.bag (/scan /odom /tf /tf_static), tidak di-commit.

## Percobaan
1. Run pertama: gazebo `gui:=false` diabaikan launch (gui hardcoded true), tidak masalah. Awalnya tidak ada
   `robot_state_publisher` sehingga TF base_footprint -> base_scan hilang dan gmapping membuang semua pesan.
   Diperbaiki dengan memakai `turtlebot3_slam.launch` (include turtlebot3_remote.launch).
2. Run kedua: tujuan 'kamar tenggara' gagal dua kali (aborted, lalu timeout). Robot terjebak di dalam kamar,
   move_base sempat macet di status PREEMPTING setelah mission_manager dimatikan, harus di-restart.
   Pintu kamar (lebar sekitar 0.9 m) tertutup di peta karena scan matching meleset (linearUpdate 1.0 m terlalu jarang),
   dinding timur bergeser sekitar 0.3 m.
3. Run ketiga: peta kembali tidak konsisten di kamar tenggara, dihentikan.
4. Parameter gmapping diubah di mapping.launch: linearUpdate 0.25, angularUpdate 0.1 (default 1.0 / 0.2).
   Run keempat: semua kamar terpetakan, tapi bagian atas ruang timur dan kamar kecil belum terlihat
   (tujuan kamar_tenggara_b (6.0,-3.3) timeout 204 s, tujuan celah_selatan_utara (1.1,0.7) gagal 177 s, dilewati).
5. Run kelima (final): titik eksplorasi ditambah (kamar kecil via pintu (2.8,4.6), ruang timur utara),
   titik yang selalu gagal dibuang. 17 titik + home, semuanya sukses.

## Run final
- 17 titik + kembali ke home, semua status sukses, tanpa retry.
- Waktu simulasi 434 s (7.2 menit); waktu nyata 498 s (8.3 menit).
- Detail per titik: results/explore_result.csv.
- Hasil: dinding semua ruangan tertutup. Sisi selatan ruang selatan terbuka karena memang tidak ada dinding
  di model house (area y < -3.6 tidak terdeteksi, tetap unknown). Ada sedikit area unknown di tengah
  ruang timur utara dan di dalam kamar kecil.
- Peta bergeser kecil (sekitar 0.1-0.2 m) terhadap koordinat world, jadi titik patroli sebaiknya diambil dari
  peta (map.png / RViz), bukan dari koordinat world model.
- Ada beberapa titik kecil (kaki meja) di ruang tengah sekitar y 2-3.5, salah satunya di (-2.0, 2.0);
  jangan taruh goal tepat di situ.

## Smoke test eas_patrol.launch
- amcl + move_base + 3 node jalan. Titik s2 (-3.5, 3.0) dan home sukses.
- Titik s1 (-2.0, 2.0) gagal dua kali (111 s) karena tepat di kaki meja (sel occupied di peta);
  mission_manager melewatinya sesuai rancangan.
- path_logger menulis ringkasan jarak 7.82 m dalam 310 s (sim).
