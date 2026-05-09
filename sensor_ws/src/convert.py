#!/usr/bin/env python
# -*- coding: utf-8 -*-
import rospy
from sensor_msgs.msg import PointCloud2, PointField
import sensor_msgs.point_cloud2 as pc2
from livox_ros_driver2.msg import CustomMsg

def callback(msg):
    fields = [
        PointField('x', 0, PointField.FLOAT32, 1),
        PointField('y', 4, PointField.FLOAT32, 1),
        PointField('z', 8, PointField.FLOAT32, 1),
        PointField('intensity', 12, PointField.FLOAT32, 1),
    ]
    points = [[p.x, p.y, p.z, float(p.reflectivity)] for p in msg.points]
    pc2_msg = pc2.create_cloud(msg.header, fields, points)
    pub.publish(pc2_msg)

if __name__ == '__main__':
    rospy.init_node('livox_converter')
    pub = rospy.Publisher('/livox/pcl2', PointCloud2, queue_size=10)
    rospy.Subscriber('/livox/lidar', CustomMsg, callback)
    rospy.loginfo("翻译官已上线！正在将 /livox/lidar 转换为 /livox/pcl2...")
    rospy.spin()
