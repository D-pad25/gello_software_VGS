import rospy
import std_msgs.msg
from experiments import Gripper_Sub
import numpy as np


def init_gripper_communication():
    """Initializes the ROS publisher and subscriber for gripper control."""
    rospy.init_node('xarm_gripper_node', anonymous=True)
    gripper_pose_sub = Gripper_Sub.GripperPoseSubscriber()
    gripper_pose_pub = rospy.Publisher('/gripper_command', std_msgs.msg.Int16, queue_size=10)
    return gripper_pose_sub, gripper_pose_pub

 
def get_normalized_gripper_position(gripper_pose_sub) -> float:
    """Returns the gripper position as a normalized float in [0.0, 1.0]."""
    raw_gripper_pos = gripper_pose_sub.get_latest_position()
    try:
        return max(0.0, min(1.0, float(raw_gripper_pos) / 255.0))
    except Exception:
        rospy.logwarn(f"Invalid gripper pose received: {raw_gripper_pos}")
        return 0.0


def publish_gripper_command(gripper_pose_pub, normalized_pos: float):
    """
    Publishes a gripper command via ROS.

    Args:
        gripper_pose_pub: ROS publisher object
        normalized_pos: Normalized gripper command in range [0.0, 1.0]
    """
    # Scale normalized input [0.0, 1.0] to [0, 200]
    scaled_value = max(0, min(200, int(round(normalized_pos * 200))))
    print(f'sending messagee {scaled_value}')
    # Create and publish message
    msg = std_msgs.msg.Int16()
    msg.data = scaled_value
    gripper_pose_pub.publish(msg)

def test_gripper_loop():
    """Test routine to validate gripper publisher and subscriber communication."""
    sub, pub = init_gripper_communication()
    rospy.sleep(1.0)  # allow time for connection

    test_values = [0.2, 0.5, 0.8, 0]  # fully open, half closed, fully closed

    print("🔧 Gripper command test started...")
    try:
        for value in test_values:
            print(f"\n➡️  Sending gripper command: {value:.2f}")
            publish_gripper_command(pub, value)

            # Give time for physical or simulated system to respond
            rospy.sleep(2.0)

            feedback = get_normalized_gripper_position(sub)
            print(f"📥 Gripper feedback (normalized): {feedback:.3f}")
    except rospy.ROSInterruptException:
        print("🛑 ROS interrupted.")
    except KeyboardInterrupt:
        print("🛑 Test manually stopped.")
    print("✅ Gripper test completed.")

if __name__ == "__main__":
    test_gripper_loop()
