import rospy
from sensor_msgs.msg import Image
import cv2
import numpy as np
from cv_bridge import CvBridge
from typing import Optional, Tuple
import time

class ROSClientCamera:
    def __init__(self, rgb_topic: str, depth_topic: str):
        self.bridge = CvBridge()
        self.latest_rgb = None
        self.latest_depth = None

        rospy.Subscriber(rgb_topic, Image, self.rgb_callback, queue_size=1, buff_size=2**24)
        rospy.Subscriber(depth_topic, Image, self.depth_callback, queue_size=1, buff_size=2**24)

        # 🔥 Wait until frames arrive
        print("Waiting for first camera frames...")
        timeout = time.time() + 10.0  # 5 seconds timeout
        while (self.latest_rgb is None or self.latest_depth is None) and not rospy.is_shutdown():
            if time.time() > timeout:
                raise RuntimeError("Timeout while waiting for camera frames.")
            time.sleep(0.05)  # small sleep, avoid
        print("got frame")

    def rgb_callback(self, msg: Image):
        self.latest_rgb = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

    def depth_callback(self, msg: Image):
        self.latest_depth = self.bridge.imgmsg_to_cv2(msg, desired_encoding='passthrough')

    def read(self, img_size: Optional[Tuple[int, int]] = (640, 480)) -> Tuple[np.ndarray, np.ndarray]:
        if self.latest_rgb is None or self.latest_depth is None:
            rospy.logwarn_throttle(5.0, "Waiting for camera frames...")
            print("no")
            return np.zeros((1, 1, 3), dtype=np.uint8), np.zeros((1, 1), dtype=np.uint16)

        rgb = self.latest_rgb   
        depth = self.latest_depth

        if img_size is not None:
            rgb = cv2.resize(rgb, img_size, interpolation=cv2.INTER_LINEAR)
            depth = cv2.resize(depth, img_size, interpolation=cv2.INTER_NEAREST)

        return rgb, depth


if __name__ == "__main__":
    rospy.init_node('camera_client_launcher', anonymous=True)

    client = ROSClientCamera(
        rgb_topic="/wrist_camera/color/image_raw",
        depth_topic="/wrist_camera/aligned_depth_to_color/image_raw"
    )

    rate = rospy.Rate(10)  # 10Hz

    while not rospy.is_shutdown():
        rgb, depth = client.read()
        if rgb is not None:
            cv2.imshow("RGB", rgb)
        if depth is not None:
            cv2.imshow("Depth", depth / 10000.0)  # scale depth nicely for viewing
        cv2.waitKey(1)
        rate.sleep()
