#!/usr/bin/env python3
import math
import rospy
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from nav_msgs.msg import Path

path = Path()
path.header.frame_id = 'map'
dist = 0.0
t0 = None


def on_pose(msg):
    global dist, t0
    if t0 is None:
        t0 = rospy.Time.now()
    if path.poses:
        a = path.poses[-1].pose.position
        b = msg.pose.pose.position
        dist += math.hypot(b.x - a.x, b.y - a.y)
    path.poses.append(PoseStamped(header=msg.header, pose=msg.pose.pose))
    path.header.stamp = msg.header.stamp
    pub.publish(path)


def save():
    if t0 is None:
        return
    dur = (rospy.Time.now() - t0).to_sec()
    with open(out_file, 'w') as f:
        f.write("jarak_m,waktu_s\n%.2f,%.1f\n" % (dist, dur))
    rospy.loginfo("Jarak %.2f m, waktu %.1f s -> %s", dist, dur, out_file)


rospy.init_node('path_logger')
out_file = rospy.get_param('~out_file', '/tmp/path_summary.csv')
pub = rospy.Publisher('/robot_path', Path, queue_size=1)
rospy.Subscriber('/amcl_pose', PoseWithCovarianceStamped, on_pose)
rospy.on_shutdown(save)
rospy.spin()
