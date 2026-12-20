import copy
from docx.text.paragraph import Paragraph
from docx.table import Table
import csv
import os
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PKG = os.path.join(ROOT, 'eas_5022241013')
RES = os.path.join(PKG, 'results')
FIG = os.path.join(os.path.dirname(__file__), 'figures')
OUT = os.path.join(os.path.dirname(__file__), 'Laporan_EAS_5022241013.docx')

d = Document(os.path.join(ROOT, 'Template Laporan EAS Sistem Robot Otonom.docx'))
P = list(d.paragraphs)   # indeks mengacu ke template asli
T = list(d.tables)


def read_csv(name):
    with open(os.path.join(RES, name)) as f:
        return list(csv.DictReader(f))


def clean_run(r):
    r.font.italic = False
    r.font.color.rgb = RGBColor(0, 0, 0)
    r.font.size = None


def set_par(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return p
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    clean_run(runs[0])
    return p


def fill_par(p, texts):
    # paragraf pertama memakai p, sisanya salinan setelahnya
    if isinstance(texts, str):
        texts = [texts]
    set_par(p, texts[0])
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cur = p
    for t in texts[1:]:
        new = copy.deepcopy(p._p)
        cur._p.addnext(new)
        cur = Paragraph(new, p._parent)
        set_par(cur, t)
    return cur


def blank(p):
    set_par(p, '')


def cell_text(cell, text, bold=False, size=None):
    par = cell.paragraphs[0]
    for r in list(par.runs):
        r._r.getparent().remove(r._r)
    r = par.add_run(str(text))
    r.bold = bold or None
    if size:
        r.font.size = Cm(size / 28.35)
    return par


def fill_table(t, rows, size=9):
    from docx.oxml import OxmlElement
    need = len(rows) + 1 - len(t.rows)
    for _ in range(max(0, need)):
        t._tbl.append(copy.deepcopy(t.rows[-1]._tr))
    for extra in list(t.rows)[len(rows) + 1:]:
        t._tbl.remove(extra._tr)
    for i, row in enumerate(rows, 1):
        for j, v in enumerate(row):
            cell_text(t.cell(i, j), v, size=size)
    if len(t.rows) <= 10:
        for r in list(t.rows)[:-1]:
            for c in r.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True
    for r in t.rows:
        trPr = r._tr.get_or_add_trPr()
        if trPr.find(qn('w:cantSplit')) is None:
            trPr.append(OxmlElement('w:cantSplit'))


def code(t, text):
    c = t.cell(0, 0)
    first = c.paragraphs[0]
    proto = copy.deepcopy(first._p)
    pr = Paragraph(proto, c)
    for r in pr.runs[1:]:
        proto.remove(r._r)
    pr.runs[0]._r.clear_content()
    for p in list(c.paragraphs):
        p._p.getparent().remove(p._p)
    for line in text.split('\n'):
        el = copy.deepcopy(proto)
        c._tc.append(el)
        par = Paragraph(el, c)
        par.runs[0].text = line
        par.paragraph_format.space_after = 0


def picture(t, name, width_cm=None, max_h=9.0):
    from PIL import Image
    path = os.path.join(RES if not name.startswith('stA') else FIG, name)
    w, h = Image.open(path).size
    t.cell(0, 0)._tc.tcPr.tcW.w = 9070
    for g in t._tbl.tblGrid.findall(qn('w:gridCol')):
        g.set(qn('w:w'), '9070')
    cw = 9070 / 567 - 0.4
    width = min(width_cm or cw, cw)
    if width * h / w > max_h:
        width = max_h * w / h
    par = t.cell(0, 0).paragraphs[0]
    for r in list(par.runs):
        r._r.getparent().remove(r._r)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(path, width=Cm(width))


# sampul dan pernyataan
t0 = T[0]
for gc, w in zip(t0._tbl.tblGrid.findall(qn('w:gridCol')), (Cm(4), Cm(11))):
    gc.set(qn('w:w'), str(w.twips))
for row in t0.rows:
    row.cells[0].width, row.cells[1].width = Cm(4), Cm(11)
cell_text(t0.cell(0, 1), ': Muhammad Zahran Razzaq')
cell_text(t0.cell(1, 1), ': 5022241013')
cell_text(t0.cell(3, 1), ': https://github.com/zahran-rzq/SRO_robot_patroli')
cell_text(t0.cell(4, 1), ': https://youtu.be/mCseInRhQa8')
cell_text(t0.cell(5, 1), ': https://github.com/zahran-rzq/SRO_robot_patroli/tree/main/bags')
set_par(P[15], 'Surabaya, 20 Desember 2026')
set_par(P[17], 'Nama / NRP: Muhammad Zahran Razzaq / 5022241013')
fill_par(P[19], 'Dalam pengerjaan proyek ini, saya memanfaatkan model AI Gemini sebagai alat bantu untuk penulisan kode ROS, konfigurasi launch, debugging, dan perapian struktur laporan. Arahan rancangan sistem, penentuan batasan pengerjaan, pengujian langsung simulasi di Gazebo dan RViz, serta pemeriksaan ulang isi kode, rosbag, dan laporan terhadap ketentuan soal tetap saya lakukan sendiri.')
for idx in (23, 24, 25):
    P[idx]._p.getparent().remove(P[idx]._p)

env = [
    'Ubuntu 20.04.6 LTS dalam distrobox (container) di atas host Ubuntu 22.04.5 LTS, kernel 6.8.0-149',
    'ROS 1 Noetic',
    'TurtleBot3 Burger (export TURTLEBOT3_MODEL=burger)',
    'turtlebot3_house (Gazebo 11)',
    'gmapping (pemetaan), map_server, amcl, move_base dengan navfn (global) dan DWA (lokal)',
    'Intel Core i7-13650HX, RAM 19 GB (free -g)',
]
for i, v in enumerate(env, 1):
    cell_text(T[1].cell(i, 1), v)

# bab 1
fill_par(P[29], [
    'Diagram pada Gambar 1.1 menyusun sistem menurut alur Sense–Think–Act. Sensor dan akuisisi sepenuhnya disediakan simulasi: LDS-01, IMU, dan encoder roda dimodelkan oleh plugin Gazebo dari turtlebot3_gazebo yang menerbitkan /scan, /imu, dan /odom. Tiga node yang saya tulis sendiri (mission_manager, safety_monitor, path_logger) menempati blok persepsi, keputusan, dan pencatatan. Blok lokalisasi, perencanaan, dan kontrol memakai paket bawaan, sesuai ketentuan soal.'])
picture(T[2], 'stA_diagram.png')
fill_table(T[3], [
    ['Sensor', 'Model LDS-01, IMU, encoder (Gazebo)', 'Dunia simulasi', 'Data mentah sensor'],
    ['Akuisisi', 'turtlebot3_gazebo (plugin laser, imu, diff_drive)', 'Model robot di Gazebo', '/scan, /imu, /odom, tf odom→base_footprint'],
    ['Persepsi', 'safety_monitor.py; gmapping saat pemetaan', '/scan', '/obstacle_status; peta /map'],
    ['Lokalisasi', 'amcl, map_server', '/scan, /odom, /map, /initialpose', '/amcl_pose, tf map→odom'],
    ['Perencanaan', 'move_base: navfn (global), DWA (lokal), costmap', '/map, /scan, /amcl_pose, goal', 'Jalur global dan lokal'],
    ['Keputusan', 'mission_manager.py (path_logger.py mencatat jalur)', 'patrol_points.yaml, hasil goal', 'Goal ke move_base, /patrol_state, CSV hasil'],
    ['Kontrol', 'dwa_local_planner di dalam move_base', 'Jalur dan costmap lokal', '/cmd_vel'],
    ['Aktuator', 'Plugin diff_drive Gazebo', '/cmd_vel', 'Putaran roda kiri dan kanan'],
])

fill_par(P[42], [
    'Gambar 1.3 diambil dengan rosrun tf view_frames saat misi berjalan. Frame map adalah kerangka acuan global yang menempel pada peta hasil gmapping; titik patroli dan goal move_base dinyatakan di sini. Frame odom adalah kerangka odometri. Posisi robot di odom kontinu dan halus, tetapi bergeser pelan dari posisi sebenarnya karena slip roda dan galat integrasi. Frame base_footprint menempel pada robot, diproyeksikan ke lantai, dan menjadi titik acuan yang dipakai costmap dan DWA. Frame base_scan terpasang pada pemindai LDS-01 dengan offset tetap dari base_link, sehingga titik-titik /scan dapat dipindahkan ke base_footprint dan seterusnya ke map.',
    'Di pohon TF hasil view_frames, map→odom diterbitkan oleh amcl (sekitar 5 Hz), odom→base_footprint oleh Gazebo (sekitar 30 Hz), dan transform dari base_footprint ke base_link, base_scan, imu_link serta roda diterbitkan robot_state_publisher dari URDF. Transformasi map→odom diperlukan karena tidak ada satu sumber yang sekaligus halus dan benar secara global. Odometri halus tetapi mengalami drift, sedangkan koreksi dari pencocokan scan terhadap peta hanya datang sesekali dan bisa melompat. Dengan menaruh koreksi AMCL pada map→odom, rantai map→odom→base_footprint tetap kontinu untuk pengendali, sementara posisi robot di peta tetap terkoreksi. AMCL menghitung T(map→odom) = T(map→base) · T(odom→base)⁻¹ pada setiap pembaruan, dan pohon TF tetap berbentuk pohon karena odom tidak punya dua induk.'])
picture(T[4], 'rqt_graph.png', max_h=9)
picture(T[6], 'frames.png', max_h=9)

# bab 2
code(T[7], '''eas_5022241013/
├── CMakeLists.txt
├── package.xml
├── config/    explore_points.yaml  patrol_points.yaml
├── launch/    mapping.launch  eas_patrol.launch
├── maps/      map.pgm  map.yaml
├── msg/       ObstacleStatus.msg
├── srv/       StartPatrol.srv
├── rviz/      eas.rviz
├── results/   log, CSV, gambar hasil eksperimen
└── scripts/   mission_manager.py  safety_monitor.py
               path_logger.py  pose_analysis.py''')
fill_table(T[8], [
    ['mission_manager', 'Membaca titik dari YAML, mengirim goal berurutan, mencoba ulang satu kali, melewati titik yang gagal, menulis CSV hasil', '(menunggu /amcl_pose saat start)', '/patrol_state (String, latched)', 'Action client move_base; server /start_patrol'],
    ['safety_monitor', 'Mencari rintangan terdekat pada setiap scan dan menandai bahaya jika jarak < 0,25 m', '/scan', '/obstacle_status (ObstacleStatus)', '-'],
    ['path_logger', 'Mengakumulasi /amcl_pose menjadi jalur untuk RViz dan menghitung total jarak dan waktu', '/amcl_pose', '/robot_path (nav_msgs/Path)', '-'],
])
fill_par(P[52], 'Isi kedua berkas ada di bawah. ObstacleStatus.msg memakai header dari pesan LaserScan sehingga stempel waktunya sama dengan scan asalnya. distance dan angle menyatakan rintangan terdekat (angle dalam rad terhadap base_scan, 0 di depan robot), dan danger bernilai true bila distance di bawah ambang danger_dist (parameter, bawaan 0,25 m). StartPatrol.srv menerima path berkas YAML titik patroli; bila string kosong dipakai berkas dari parameter launch. Respons berisi success dan message.')
code(T[9], '''# msg/ObstacleStatus.msg
Header header
float32 distance
float32 angle
bool danger

# srv/StartPatrol.srv
string points_file
---
bool success
string message''')
fill_table(T[10], [
    ['mission_manager ke move_base', 'Action (move_base_msgs/MoveBaseAction)', 'MoveBaseGoal / Result / Feedback', 'Menuju satu titik butuh puluhan detik dan hasilnya bisa sukses, gagal, atau dibatalkan. Action memberi umpan balik, bisa dibatalkan saat timeout 120 s, dan hasilnya jelas per goal.'],
    ['/scan ke safety_monitor, amcl, move_base', 'Topic', 'sensor_msgs/LaserScan', 'Aliran data sensor kontinu dengan banyak pelanggan. Pelanggan baru cukup subscribe tanpa mengubah penerbit, dan data lama yang hilang tidak masalah.'],
    ['/obstacle_status', 'Topic', 'eas_5022241013/ObstacleStatus', 'Status terbaru diterbitkan di setiap scan dan boleh dibaca banyak node atau direkam ke bag.'],
    ['/start_patrol', 'Service', 'eas_5022241013/StartPatrol', 'Perintah sekali jalan dengan jawaban langsung (berhasil atau tidak) dan membawa argumen berupa berkas titik. Topic tidak memberi balasan, action berlebihan untuk pemicu ini.'],
    ['/patrol_state', 'Topic (latched)', 'std_msgs/String', 'Status misi berubah jarang. Latched supaya node atau rosbag yang mulai belakangan tetap menerima status terakhir.'],
    ['/amcl_pose, /robot_path, /cmd_vel, /odom', 'Topic', 'PoseWithCovarianceStamped, Path, Twist, Odometry', 'Data kontinu: lokalisasi ke path_logger, jalur ke RViz, perintah kecepatan dari DWA ke aktuator, dan odometri dari Gazebo.'],
])
fill_par(P[59], [
    'eas_patrol.launch menjalankan turtlebot3_remote (robot_state_publisher), map_server dengan maps/map.yaml, amcl dengan pose awal (−3,0; 1,0) yang sama dengan titik spawn robot, move_base, lalu ketiga node buatan sendiri. RViz bersifat opsional lewat argumen open_rviz. Gazebo dijalankan terpisah sebelum launch ini, hal yang diizinkan soal.',
    'Titik patroli tidak ada di kode. mission_manager membaca berkas dari parameter ~points_file (argumen launch points_file), jadi titik diganti dengan mengedit config/patrol_points.yaml atau menunjuk berkas lain. Pemicu service dapat dipakai juga: dengan autostart:=false, node menunggu panggilan rosservice call /start_patrol "points_file: \'/path/titik.yaml\'".'])
code(T[11], '''export TURTLEBOT3_MODEL=burger
roslaunch turtlebot3_gazebo turtlebot3_house.launch      # terminal 1
roslaunch eas_5022241013 eas_patrol.launch               # terminal 2
# mode manual: autostart:=false lalu
rosservice call /start_patrol "points_file: ''"''')

# bab 3
code(T[12], '''export TURTLEBOT3_MODEL=burger
roslaunch turtlebot3_gazebo turtlebot3_house.launch
roslaunch eas_5022241013 mapping.launch      # gmapping + move_base + mission_manager (tanpa teleop)
rosbag record -O mapping.bag /scan /odom /tf /tf_static
rosrun map_server map_saver -f maps/map''')
fill_par(P[65], [
    'Soal mengizinkan teleop untuk pemetaan, tetapi saya tidak memakainya. Robot saya gerakkan secara otonom: mapping.launch menjalankan turtlebot3_slam (gmapping), move_base di atas peta yang sedang tumbuh, dan mission_manager yang sama dengan misi patroli, memakai config/explore_points.yaml berisi 17 titik di seluruh ruangan. Cara ini membuat rute pemetaan dapat diulang persis, dan sekaligus menguji mission_manager lebih awal. Sebagai konsekuensinya titik eksplorasi harus ditentukan sambil melihat peta yang terbentuk, jadi prosesnya lewat beberapa kali percobaan.',
    'Percobaan pertama gagal karena robot_state_publisher belum jalan, sehingga TF base_footprint→base_scan tidak ada dan gmapping membuang semua scan. Saya beralih ke turtlebot3_slam.launch yang sudah menyertakan turtlebot3_remote. Pada percobaan kedua dan ketiga, tujuan di kamar tenggara gagal (aborted lalu timeout), move_base sempat macet di status PREEMPTING dan harus dijalankan ulang, dan peta kamar tenggara tidak konsisten. Pintu kamar selebar sekitar 0,9 m tertutup di peta dan dinding timur bergeser kira-kira 0,3 m. Penyebabnya, menurut saya, linearUpdate bawaan 1,0 m terlalu jarang untuk scan matching saat robot berbelok di ruang sempit. Saya menurunkan linearUpdate menjadi 0,25 m dan angularUpdate menjadi 0,1 rad (bawaan 1,0 dan 0,2) di mapping.launch, dengan konsekuensi beban CPU gmapping lebih tinggi.',
    'Percobaan keempat memetakan semua kamar, tetapi ruang timur bagian atas dan kamar kecil belum terlihat. Tujuan kamar_tenggara_b timeout 204 s dan celah_selatan_utara gagal 177 s. Pada percobaan kelima (final) saya menambah titik lewat pintu kamar kecil di (2,8; 4,6) dan di ruang timur utara, serta membuang titik yang selalu gagal. Hasilnya 17 titik ditambah kembali ke home, semuanya sukses tanpa retry, dalam 434 s waktu simulasi (498 s waktu nyata). Bag mapping.bag berdurasi 499 s dan berisi 57.291 pesan (/scan, /odom, /tf, /tf_static). Peta disimpan dengan map_saver pada resolusi 0,05 m/piksel, ukuran 384×384, origin (−10; −10).'])
picture(T[13], 'map.png')
fill_par(P[69], 'Seluruh dinding ruangan tertutup dan pintu-pintunya terbaca sebagai celah. Sisi selatan ruang selatan terbuka karena model house memang tidak punya dinding di sana (area y < −3,6 m tetap unknown). Masih ada sedikit area unknown di tengah ruang timur utara dan di dalam kamar kecil. Peta bergeser sekitar 0,1 sampai 0,2 m terhadap koordinat world, sehingga titik patroli saya ambil dari peta di RViz, bukan dari koordinat model. Kaki meja di ruang tengah (sekitar y 2 sampai 3,5) muncul sebagai titik kecil yang terisi, dan ini nanti berpengaruh pada pemilihan titik patroli.')

# bab 4
pr = read_csv('patrol_result.csv')
fill_table(T[14], [[r['name'], r['room'], r['x'], r['y'], r['yaw'], 'Tercapai (%s s)' % r['duration_s']] for r in pr[:5]], size=9)
code(T[15], open(os.path.join(PKG, 'config', 'patrol_points.yaml')).read().rstrip())
code(T[16], 'export TURTLEBOT3_MODEL=burger\nroslaunch turtlebot3_gazebo turtlebot3_house.launch\nroslaunch eas_5022241013 eas_patrol.launch open_rviz:=true\nrosbag record -O mission.bag /odom /amcl_pose /scan /cmd_vel /tf /tf_static \\\n    /obstacle_status /patrol_state /robot_path')
picture(T[17], 'rviz_mission.png')
fill_par(P[81], [
    'Lima titik patroli ada di lima ruangan berbeda dan clearance-nya dari peta minimal 0,45 m. Titik pertama saya coba di (−2,0; 2,0) pada uji awal, tetapi gagal dua kali selama 111 s karena tepat berada di kaki meja yang terisi di peta (smoke test eas_patrol.launch). mission_manager melewatinya sesuai rancangan, dan titik itu saya ganti dengan p1 di (−4,0; 3,4). Satu run misi sudah cukup: p1 sampai p5 dan home semuanya tercapai pada percobaan pertama, tanpa retry dan tanpa mengubah parameter.',
    'Misi dimulai pada waktu simulasi 41,4 s dan selesai 344,1 s, jadi 302,7 s. Titik paling lama adalah p5 (82,8 s) dan p2 (75,9 s), keduanya jauh dari titik sebelumnya dan p5 harus melewati pintu sempit. Di log move_base hanya ada dua baris recovery "clear layer obstacles" pada detik ke-38, sebelum misi dimulai, saat costmap baru aktif dan TF map belum tersedia. Saat menuju p5 muncul tiga peringatan "DWA planner failed to produce path" pada detik 229 sampai 233 yang pulih sendiri dalam kurang dari 4 s. Jarak tempuh dari path_logger 59,04 m dalam 378,9 s; waktu ini dihitung sejak pose AMCL pertama sehingga lebih panjang dari waktu patroli. mission.bag berdurasi 401 s, 44.953 pesan, dan berisi semua topik yang diminta soal.'])

# bab 5
fill_par(P[86], [
    'Pose robot 2D adalah tiga bilangan (x, y, θ): posisi pada bidang lantai dan sudut hadap terhadap sumbu x frame acuan, dengan θ positif berlawanan arah jarum jam. ROS memakai quaternion (x, y, z, w) untuk orientasi karena representasi ini bekerja untuk rotasi 3D tanpa singularitas gimbal lock seperti sudut Euler, mudah dikomposisikan dengan perkalian, dan tidak perlu menangani lompatan ±π. Harganya, empat angka lebih sulit dibaca langsung, jadi untuk menghitung arah ke titik patroli saya perlu θ.',
    'Penurunan. Quaternion satuan q = (x, y, z, w) bersesuaian dengan matriks rotasi R. Elemen yang diperlukan adalah R₁₀ = 2(xy + wz), R₀₀ = 1 − 2(y² + z²). Untuk urutan rotasi Z-Y-X (yaw ψ, pitch, roll), R₀₀ = cosψ·cosφ dan R₁₀ = sinψ·cosφ dengan φ sudut pitch. Maka tan ψ = R₁₀ / R₀₀ (faktor cos pitch saling meniadakan), sehingga',
    'θ = atan2( 2(w·z + x·y), 1 − 2(y² + z²) ).',
    'Robot di lantai datar hanya berputar terhadap sumbu z, jadi x = y = 0 dan w² + z² = 1. Rumus menjadi θ = atan2(2wz, 1 − 2z²) = atan2(2wz, w² − z²). Dengan z = sin(θ/2) dan w = cos(θ/2), diperoleh sin θ = 2wz dan cos θ = w² − z², sehingga θ = 2·atan2(z, w). Karena atan2 dipakai, θ tetap berada di (−π, π] untuk semua kuadran.',
    'Rumus ini saya implementasikan di scripts/pose_analysis.py dan saya bandingkan dengan tf.transformations.euler_from_quaternion pada 8 sampel /odom dari mission.bag, dengan selang sekitar 57 s. Tabel 5.1 menampilkan semuanya. Selisihnya 0 pada ketelitian enam desimal, yang memang diharapkan karena keduanya menghitung hal yang sama untuk kasus planar.'])
ya = read_csv('yaw_table.csv')
fill_table(T[18], [['%.1f' % float(r['t']), '%.4f' % float(r['qz']), '%.4f' % float(r['qw']),
                    '%.6f' % float(r['yaw_manual']), '%.6f' % float(r['yaw_tf']),
                    '%.1e' % abs(float(r['diff']))] for r in ya])

# tabel odom vs amcl: salin gaya Tabel 5.1 dan sisipkan setelah teks penutup bab 5.2
oa = read_csv('odom_vs_amcl.csv')
cap = copy.deepcopy(P[87]._p)
tbl = copy.deepcopy(T[18]._tbl)
P[88]._p.addprevious(cap)
cap.addnext(tbl)
cap_par = Paragraph(cap, P[88]._parent)
set_par(cap_par, 'Tabel 5.2 Pose /odom dan /amcl_pose pada waktu yang sama')
cap_par.paragraph_format.keep_with_next = True
t2 = Table(tbl, P[88]._parent)
hdr = ['Waktu (s)', 'AMCL x, y (m)', 'Odom x, y (m)', 'Galat posisi (m)', 'AMCL θ (rad)', 'Odom θ (rad)']
# kolom tabel salinan: pertahankan 6 kolom
for j, h in enumerate(hdr):
    cell_text(t2.cell(0, j), h, bold=True, size=9)
rows2 = [['%.1f' % float(r['t']), '%.2f, %.2f' % (float(r['amcl_x']), float(r['amcl_y'])),
          '%.2f, %.2f' % (float(r['odom_x']), float(r['odom_y'])), '%.3f' % float(r['pos_err']),
          '%.3f' % float(r['amcl_yaw']), '%.3f' % float(r['odom_yaw'])] for r in oa]
fill_table(t2, rows2)
spacer = copy.deepcopy(P[89]._p)
tbl.addnext(spacer)

picture(T[19], 'trajectory.png', max_h=10)
fill_par(P[91], [
    'Gambar 5.1 diproduksi scripts/pose_analysis.py (python3 scripts/pose_analysis.py ../bags/mission.bag maps/map.yaml hasil/) dari mission.bag. Skrip membaca /odom dan /amcl_pose, menggambar posisi dan panah θ di atas map.pgm, lalu menyimpan yaw_table.csv, odom_vs_amcl.csv, dan pose_error.png. Odom Gazebo pada turtlebot3_house dimulai di (−3, 1), sama dengan pose awal AMCL, sehingga kedua lintasan langsung sebangun tanpa transformasi tambahan.',
    'Kedua lintasan hampir berimpit, namun terpisah di beberapa segmen. Pada Tabel 5.2, galat posisi terbesar dari 8 sampel adalah 0,335 m pada t = 114,6 s, saat robot di ruang timur laut setelah menempuh jarak jauh, sedangkan di awal hanya 0,021 m. Dari seluruh pesan yang disinkronkan, galat posisi rata-rata 0,152 m dan maksimum 0,429 m. Galat yaw rata-rata 1,80° dengan maksimum 4,32°. Odometri roda mengintegrasikan kecepatan, sehingga slip saat berbelok dan galat kecil pada setiap langkah menumpuk menjadi drift yang tumbuh bersama jarak tempuh. AMCL membandingkan scan dengan peta dan menggeser map→odom, sehingga estimasi di frame map tidak ikut menumpuk. Pada akhir misi galat posisi turun menjadi 0,003 m ketika robot kembali ke home.',
    'Satu catatan. Garis acuan galat ini adalah AMCL, bukan posisi sebenarnya dari Gazebo, jadi angka di atas adalah selisih kedua estimasi. AMCL sendiri punya ketidakpastian, dan peta bergeser sekitar 0,1 sampai 0,2 m terhadap world. Pada dua sampel terakhir pose AMCL identik (−3,100; 0,957) karena filter tidak diperbarui saat robot diam, sementara odom masih berubah sedikit, sehingga galat 0,096 m di akhir tabel tidak berarti drift baru.'])

# bab 6
fill_par(P[95], [
    'Robot melakukan satu misi penuh tanpa teleop: lima titik di lima ruangan dan kembali ke home, semuanya tercapai pada run pertama dalam 302,7 s waktu simulasi. Peta turtlebot3_house terbentuk setelah lima percobaan eksplorasi otonom, dan yang paling menentukan kualitasnya adalah perubahan linearUpdate dan angularUpdate. Konversi quaternion ke yaw yang saya turunkan cocok dengan euler_from_quaternion, dan drift odometri terhadap AMCL berukuran rata-rata 0,152 m, cukup kecil untuk rumah seluas ini.',
    'Keterbatasannya cukup jelas. Peta bergeser dari koordinat world dan masih punya area unknown, titik patroli dipilih manual dan harus menghindari kaki meja, serta mission_manager hanya mengulang satu kali lalu melewati titik yang gagal tanpa mencoba titik pengganti. safety_monitor baru menerbitkan status dan belum memengaruhi gerak robot. Seluruh pengujian juga hanya dilakukan di simulasi dengan satu kali run misi, jadi variasi antarrun belum terukur.',
    'Pengembangan yang masuk akal berikutnya adalah menghubungkan /obstacle_status ke perilaku berhenti atau mundur, mengevaluasi galat AMCL terhadap ground truth Gazebo, dan menjalankan misi beberapa kali dengan rintangan dinamis.'])

for p in d.paragraphs:
    if p.text.startswith('Tabel '):
        p.paragraph_format.keep_with_next = True
T[5].cell(0, 0).paragraphs[0].paragraph_format.keep_with_next = True

d.save(OUT)
