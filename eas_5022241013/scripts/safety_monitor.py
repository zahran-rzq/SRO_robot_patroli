#!/usr/bin/env python3
import math
import rospy
from sensor_msgs.msg import LaserScan
from eas_5022241013.msg import ObstacleStatus

danger_dist = 0.25


def on_scan(scan):
    best, best_i = float('inf'), 0
    for i, r in enumerate(scan.ranges):
        if math.isfinite(r) and scan.range_min <= r <= scan.range_max and r < best:
            best, best_i = r, i
    msg = ObstacleStatus()
    msg.header = scan.header
    msg.distance = best if math.isfinite(best) else scan.range_max
    msg.angle = scan.angle_min + best_i * scan.angle_increment
    msg.danger = msg.distance < danger_dist
    pub.publish(msg)
    if msg.danger:
        rospy.logwarn_throttle(2, "Rintangan dekat: %.2f m" % msg.distance)


rospy.init_node('safety_monitor')
danger_dist = rospy.get_param('~danger_dist', 0.25)
pub = rospy.Publisher('/obstacle_status', ObstacleStatus, queue_size=5)
rospy.Subscriber('/scan', LaserScan, on_scan)
rospy.spin()
