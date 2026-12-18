# Log misi patroli (eas_patrol.launch, turtlebot3_house, Gazebo GUI)

## Percobaan
- Jumlah run misi: 1. Semua 5 titik dan home sukses pada percobaan pertama, tanpa retry dan tanpa mengubah parameter.
- Run ini memakai `config/patrol_points.yaml` (5 titik di 5 ruang, clearance >= 0.45 m dari peta).
- Kegagalan: tidak ada pada run akhir.
- Recovery di log move_base: hanya dua baris "Recovery behavior will clear layer 'obstacles'" pada sim time 38 s,
  sebelum misi dimulai (costmap baru aktif, TF map belum tersedia). Tidak ada recovery, abort, atau timeout saat
  robot menuju titik. Ada 3 peringatan "DWA planner failed to produce path" pada sim time 229-233 s (menuju p5),
  semuanya pulih sendiri dalam kurang dari 4 s.
- Pesan "Timed out waiting for transform from base_footprint to map" muncul di awal saat amcl belum publish; hilang sendiri.

## Hasil per titik (results/patrol_result.csv)
| Titik | Ruang | x | y | Durasi (s sim) | Status |
|---|---|---|---|---|---|
| p1 | Ruang Tamu (barat laut) | -4.0 | 3.4 | 18.0 | sukses |
| p2 | Kamar Tidur 1 (timur laut) | 4.9 | 3.6 | 75.9 | sukses |
| p3 | Dapur (tenggara) | 5.8 | -2.0 | 30.2 | sukses |
| p4 | Ruang Tengah (selatan) | -1.2 | -1.7 | 53.8 | sukses |
| p5 | Kamar Tidur 2 (barat daya) | -6.5 | -1.5 | 82.8 | sukses |
| home | home | -3.0 | 1.0 | 42.0 | sukses |

## Total
- Waktu patroli (goal pertama sampai kembali ke home): 302.7 s sim (misi mulai di sim time 41.4 s, selesai 344.1 s).
- Jarak dan waktu dari path_logger (jejak /amcl_pose, results/path_summary.csv): 59.04 m dalam 378.9 s sim.
  Waktu itu dihitung sejak pose amcl pertama, jadi ikut menghitung masa tunggu sebelum goal pertama dan sedikit
  waktu setelah home sebelum launch dihentikan.
- Real time factor Gazebo sekitar 0.99.

## Catatan
- Odom Gazebo (turtlebot3_house) sudah mulai di (-3, 1) sehingga sejajar dengan frame map. Analisis pose tidak
  memerlukan transformasi tambahan (lihat scripts/pose_analysis.py).
- RViz dan Gazebo memakai display :0; screenshot di results/rviz_mission.png dan results/gazebo_rviz.png.
  Layer Global Map / Local Map dimatikan sebelum screenshot agar peta dan /robot_path terlihat jelas.
- rqt_graph.png adalah tangkapan layar rqt_graph asli (mode Nodes only, dengan label topik).
