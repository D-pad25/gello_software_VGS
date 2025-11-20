from dataclasses import dataclass
from typing import Tuple

import numpy as np
import tyro

from gello.zmq_core.camera_node import ZMQClientCamera


@dataclass
class Args:
    # For multiple cameras
    # ports: Tuple[int, ...] = (4000, 4001)
    
    # For single camera
    port = 4000
    hostname: str = "127.0.0.1"
    # hostname: str = "192.168.1.203"
    # hostname: str = "128.32.175.167"


def main(args):
    cameras = []
    import cv2

    images_display_names = []
    # for port in args.ports:
    #     cameras.append(ZMQClientCamera(port=port, host=args.hostname))
    #     images_display_names.append(f"image_{port}")
    #     cv2.namedWindow(images_display_names[-1], cv2.WINDOW_NORMAL)

    # For single camera
    cameras.append(ZMQClientCamera(port=args.port, host=args.hostname))
    images_display_names.append(f"image_{args.port}")
    cv2.namedWindow(images_display_names[-1], cv2.WINDOW_NORMAL)

    while True:
        for display_name, camera in zip(images_display_names, cameras):
            image, depth = camera.read()
            stacked_depth = np.dstack([depth, depth, depth]).astype(np.uint8)
            image_depth = cv2.hconcat([image[:, :, ::-1], stacked_depth])
            cv2.imshow(display_name, image_depth)
            cv2.waitKey(1)


# @dataclass
# class Args:
#     port: int = 5000             # wrist camera port
#     hostname: str = "127.0.0.1"  # server host
#     display_rate_hz: float = 10  # how often to refresh the window


# def main(args: Args):
#     # Connect to wrist camera
#     import cv2
#     import time
#     wrist_cam = ZMQClientCamera(port=args.port, host=args.hostname)
#     cv2.namedWindow("wrist_rgb", cv2.WINDOW_NORMAL)

#     # Throttle to desired rate
#     period = 1.0 / args.display_rate_hz
#     last_display = time.time()

#     while True:
#         image, _ = wrist_cam.read()   # ignore depth
#         now = time.time()

#         if now - last_display >= period:
#             cv2.imshow("wrist_rgb", image[:, :, ::-1])  # flip BGR/RGB if needed
#             cv2.waitKey(1)
#             last_display = now
            
if __name__ == "__main__":
    main(tyro.cli(Args))
