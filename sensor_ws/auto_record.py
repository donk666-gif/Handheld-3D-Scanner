#!/usr/bin/env python3
import rospy
import cv2
import os
import subprocess
import time
from sensor_msgs.msg import Image
from cv_bridge import CvBridge

# === 参数配置 ===
LIDAR_TOPIC = "/livox/lidar"
IMAGE_TOPIC = "/oak/rgb/image_rect"
DATA_DIR = os.path.expanduser("~/sensor_ws/data")
LIDAR_DIR = os.path.join(DATA_DIR, "lidar")
PHOTO_DIR = os.path.join(DATA_DIR, "photo")
NUM_POSES = 10      # 录制组数
RECORD_TIME = 3.0   # 每次雷达录制时间（秒）

bridge = CvBridge()
latest_image = None

# 回调函数：实时获取最新的一帧相机画面
def image_callback(msg):
    global latest_image
    latest_image = msg

def main():
    rospy.init_node('auto_calib_recorder', anonymous=True)
    rospy.Subscriber(IMAGE_TOPIC, Image, image_callback)
    
    # 自动创建所需的老巢文件夹
    os.makedirs(LIDAR_DIR, exist_ok=True)
    os.makedirs(PHOTO_DIR, exist_ok=True)

    print("\n==================================================")
    print(" 🚀 自动标定数据录制脚本已启动！")
    print(f" 保存路径: {DATA_DIR}")
    print("==================================================\n")
    
    # 等待相机数据流接通
    print("⏳ 等待 OAK 相机画面接通...")
    while latest_image is None and not rospy.is_shutdown():
        time.sleep(0.1)
    print("✅ 相机已就绪！\n")

    for i in range(NUM_POSES):
        # 终端回车键触发录制
        input(f"👉 准备录制第 【{i}】 组数据。请摆好棋盘格并保持静止，然后按【回车键】开始...")
        
        # 1. 抓取照片
        print(f"📸 正在抓取照片 {i}.bmp ...")
        try:
            cv_img = bridge.imgmsg_to_cv2(latest_image, "bgr8")
            photo_path = os.path.join(PHOTO_DIR, f"{i}.bmp")
            cv2.imwrite(photo_path, cv_img)
            print(f"  -> 照片已保存: {photo_path}")
        except Exception as e:
            print(f"❌ 照片保存失败: {e}")
            continue

        # 2. 后台录制 rosbag
        print(f"🎥 正在录制雷达数据 {i}.bag (请保持静止 {RECORD_TIME} 秒)...")
        bag_path = os.path.join(LIDAR_DIR, f"{i}.bag")
        
        # 启动后台进程录制 bag
        record_cmd = ["rosbag", "record", "-O", bag_path, LIDAR_TOPIC]
        p = subprocess.Popen(record_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # 倒计时等待
        time.sleep(RECORD_TIME)
        
        # 掐断 rosbag 进程
        p.terminate()
        p.wait()
        print(f"  -> 雷达包已保存: {bag_path}\n")

    print("🎉 所有 10 组数据录制完成！请执行 roslaunch camera_lidar_calibration pcdTransfer.launch 进入下一步。")

if __name__ == '__main__':
    try:
        main()
    except rospy.ROSInterruptException:
        pass
