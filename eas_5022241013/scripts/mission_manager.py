#!/usr/bin/env python3
import csv
import math
import os
import yaml
import rospy
import actionlib
from std_msgs.msg import String
from geometry_msgs.msg import PoseWithCovarianceStamped
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from actionlib_msgs.msg import GoalStatus
from eas_5022241013.srv import StartPatrol, StartPatrolResponse


def load_points(path):
    with open(path) as f:
        data = yaml.safe_load(f)
    return data['points'], data['home']


def make_goal(p):
    g = MoveBaseGoal()
    g.target_pose.header.frame_id = 'map'
    g.target_pose.header.stamp = rospy.Time.now()
    g.target_pose.pose.position.x = p['x']
    g.target_pose.pose.position.y = p['y']
    g.target_pose.pose.orientation.z = math.sin(p['yaw'] / 2)
    g.target_pose.pose.orientation.w = math.cos(p['yaw'] / 2)
    return g


def go(p):
    client.send_goal(make_goal(p))
    if not client.wait_for_result(rospy.Duration(goal_timeout)):
        client.cancel_goal()
        return 'timeout'
    return 'sukses' if client.get_state() == GoalStatus.SUCCEEDED else 'gagal'


def set_state(s):
    state_pub.publish(s)
    rospy.loginfo("Status: %s", s)


def patrol(points_file):
    points, home = load_points(points_file)
    rows = []
    for p in points + [dict(home, name='home', room='home')]:
        set_state('menuju_' + p['name'])
        t = rospy.get_time()
        status = go(p)
        if status != 'sukses':
            rospy.logwarn("Goal %s %s, coba lagi", p['name'], status)
            status = go(p)
        if status != 'sukses':
            rospy.logwarn("Goal %s dilewati", p['name'])
        else:
            rospy.loginfo("Sampai di %s (%s)", p['name'], p['room'])
        rows.append([p['name'], p['room'], p['x'], p['y'], p['yaw'], status,
                     '%.1f' % (rospy.get_time() - t), '%.1f' % t])
    d = os.path.dirname(result_csv)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(result_csv, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['name', 'room', 'x', 'y', 'yaw', 'status', 'duration_s', 'start_time'])
        w.writerows(rows)
    set_state('selesai')
    rospy.loginfo("Hasil disimpan di %s", result_csv)


def on_start(req):
    f = req.points_file or points_file
    try:
        patrol(f)
    except Exception as e:
        return StartPatrolResponse(False, str(e))
    return StartPatrolResponse(True, 'patroli selesai')


rospy.init_node('mission_manager')
points_file = rospy.get_param('~points_file')
result_csv = rospy.get_param('~result_csv', os.path.expanduser('~/patrol_result.csv'))
goal_timeout = rospy.get_param('~goal_timeout', 120)
state_pub = rospy.Publisher('/patrol_state', String, queue_size=1, latch=True)
set_state('menunggu')

client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
rospy.loginfo("Menunggu move_base...")
client.wait_for_server()
if rospy.get_param('~wait_amcl', True):
    rospy.loginfo("Menunggu /amcl_pose...")
    rospy.wait_for_message('/amcl_pose', PoseWithCovarianceStamped)

rospy.Service('/start_patrol', StartPatrol, on_start)
if rospy.get_param('~autostart', True):
    rospy.sleep(3)
    patrol(points_file)
else:
    rospy.loginfo("Siap, panggil /start_patrol")
rospy.spin()
