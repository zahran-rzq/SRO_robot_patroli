# Robot Patroli Otonom TurtleBot3 (EAS Sistem Robot Otonom)

Muhammad Zahran Razzaq, NRP 5022241013. Robot TurtleBot3 Burger di dunia `turtlebot3_house` (Gazebo, ROS 1 Noetic) membangun peta dengan gmapping, lalu berpatroli ke lima titik di lima ruangan dan kembali ke titik awal tanpa teleop. Lokalisasi memakai amcl, navigasi memakai move_base (navfn dan DWA). Node misi ditulis sendiri.

## Struktur

```
eas_5022241013/
  scripts/   mission_manager.py  safety_monitor.py  path_logger.py  pose_analysis.py
  msg/       ObstacleStatus.msg
  srv/       StartPatrol.srv
  launch/    mapping.launch  eas_patrol.launch
  config/    patrol_points.yaml  explore_points.yaml
  maps/      map.pgm  map.yaml
  rviz/      eas.rviz
  results/   log, CSV, dan gambar hasil eksperimen
report/      build_report.py, figures/, laporan (docx dan pdf)
demo.sh      menjalankan Gazebo dan misi sekaligus
```

## Dependensi

Ubuntu 20.04 dan ROS Noetic. Paket tambahan:

```
sudo apt install ros-noetic-turtlebot3* ros-noetic-slam-gmapping \
  ros-noetic-dwa-local-planner ros-noetic-amcl ros-noetic-move-base \
  ros-noetic-map-server tf2-tools python3-numpy python3-matplotlib python3-yaml
```

## Build

```
git clone https://github.com/zahran-rzq/SRO_robot_patroli.git
ln -s $(pwd)/SRO_robot_patroli/eas_5022241013 ~/catkin_ws/src/eas_5022241013
cd ~/catkin_ws && catkin_make
source devel/setup.bash
export TURTLEBOT3_MODEL=burger
```

## Pemetaan

Peta di `maps/` sudah ada. Untuk membuat ulang, jalankan Gazebo lalu launch pemetaan. Robot digerakkan otomatis oleh `mission_manager` lewat `config/explore_points.yaml` (17 titik), bukan teleop.

```
roslaunch turtlebot3_gazebo turtlebot3_house.launch
roslaunch eas_5022241013 mapping.launch
rosbag record -O mapping.bag /scan /odom /tf /tf_static     # terminal lain
rosrun map_server map_saver -f $(rospack find eas_5022241013)/maps/map   # setelah titik selesai
```

## Patroli

```
roslaunch turtlebot3_gazebo turtlebot3_house.launch
roslaunch eas_5022241013 eas_patrol.launch open_rviz:=true
```

Satu launch ini menjalankan map_server, amcl, move_base, mission_manager, safety_monitor, dan path_logger. Hasil per titik ditulis ke `results/patrol_result.csv`.

## Mengganti titik patroli

Edit `config/patrol_points.yaml` (x, y, yaw dalam frame map; ambil koordinat dari peta di RViz, jangan dari koordinat world), atau tunjuk berkas lain:

```
roslaunch eas_5022241013 eas_patrol.launch points_file:=/path/titik.yaml
```

Misi juga bisa dipicu lewat service. Dengan `autostart:=false` node menunggu panggilan:

```
roslaunch eas_5022241013 eas_patrol.launch autostart:=false
rosservice call /start_patrol "points_file: '/path/titik.yaml'"   # string kosong = pakai berkas dari launch
```

## Analisis pose

Skrip ini membaca `mission.bag`, membandingkan yaw manual dengan `euler_from_quaternion`, dan membuat plot lintasan odom dan AMCL di atas peta.

```
cd eas_5022241013
python3 scripts/pose_analysis.py ../bags/mission.bag maps/map.yaml results
```

## demo.sh

`./demo.sh` menjalankan Gazebo dan `eas_patrol.launch`. Dengan `./demo.sh --record` misi direkam ke `bags/mission.bag`. Jalankan di dalam lingkungan ROS yang sudah di-source.

## Rosbag, video, dan laporan

Berkas bag ada di folder `bags/` (`mapping.bag` dan `mission.bag`). Video demo misi patroli (Gazebo dan RViz berdampingan): https://youtu.be/mCseInRhQa8. Laporan dibuat dengan `python3 report/build_report.py` (butuh python-docx) dari template kelas.
