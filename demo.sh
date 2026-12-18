#!/bin/bash
# Jalankan di dalam distrobox ROS1 dengan workspace sudah di-source.
# Pakai: ./demo.sh [--record]
export TURTLEBOT3_MODEL=${TURTLEBOT3_MODEL:-burger}
DIR=$(cd "$(dirname "$0")" && pwd)

roslaunch turtlebot3_gazebo turtlebot3_house.launch &
GZ=$!
trap 'kill $REC $GZ 2>/dev/null' EXIT
sleep 10

if [ "$1" = "--record" ]; then
  mkdir -p "$DIR/bags"
  rosbag record -O "$DIR/bags/mission.bag" /odom /amcl_pose /scan /cmd_vel /tf /tf_static \
    /robot_path /obstacle_status /patrol_state &
  REC=$!
fi

roslaunch eas_5022241013 eas_patrol.launch open_rviz:=true
