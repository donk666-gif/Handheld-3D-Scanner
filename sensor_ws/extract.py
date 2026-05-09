import rosbag, cv2
from cv_bridge import CvBridge
try:
    bag = rosbag.Bag('/home/yjh/sensor_ws/static_calib.bag')
    for topic, msg, t in bag.read_messages(topics=['/oak/rgb/image_rect']):
        img = CvBridge().imgmsg_to_cv2(msg, 'bgr8')
        cv2.imwrite('/home/yjh/calib_ws/0.png', img)
        print("✅ 照片提取成功！")
        break
    bag.close()
except Exception as e:
    print(f"❌ 提取失败: {e}")
