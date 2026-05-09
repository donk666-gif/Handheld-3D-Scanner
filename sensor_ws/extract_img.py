import rosbag, cv2
from cv_bridge import CvBridge

bag_path = '/home/yjh/sensor_ws/static_calib.bag'
out_path = '/home/yjh/calib_ws/0.png'

print(f"🔍 正在打开数据包: {bag_path}")
try:
    bag = rosbag.Bag(bag_path)
    found = False
    for topic, msg, t in bag.read_messages(topics=['/oak/rgb/image_rect']):
        print(f"📸 成功找到照片流！当前照片格式为: {msg.encoding}")
        try:
            # 尝试转换图像格式
            img = CvBridge().imgmsg_to_cv2(msg, 'bgr8')
            # 尝试保存图像
            success = cv2.imwrite(out_path, img)
            if success:
                print(f"✅ 完美！照片已成功保存到: {out_path}")
            else:
                print(f"❌ 警告：cv2.imwrite 写入失败！(可能是路径不存在或无权限: {out_path})")
            found = True
            break
        except Exception as e:
            print(f"❌ 格式转换出错: {e}")
    
    if not found:
        print("❌ 见鬼了，循环结束了还是没找到 /oak/rgb/image_rect 话题！")
        
    bag.close()
except Exception as e:
    print(f"❌ 打开数据包失败: {e}")
