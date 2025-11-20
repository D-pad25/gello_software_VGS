import rospy
import std_msgs.msg
from experiments import prune_sub
import numpy as np


def init_prune_communication():
    """Initializes the ROS publisher and subscriber for prune control."""
    rospy.init_node('xarm_prune_node', anonymous=True)
    prune_pose_sub = prune_sub.PruneSubscriber()
    prune_pose_pub = rospy.Publisher('/prune_command', std_msgs.msg.Int16, queue_size=10)
    return prune_pose_sub, prune_pose_pub

 
def get_normalized_prune_position(prune_pose_sub) -> float:
    """Returns the prune position as a normalized float in [0.0, 1.0]."""
    raw_prune_pos = prune_pose_sub.get_latest_position()
    try:
        return raw_prune_pos
    except Exception:
        rospy.logwarn(f"Invalid prune pose received: {raw_prune_pos}")
        return 0.0


def publish_prune_command(prune_pose_pub, normalized_pos: float):
    """
    Publishes a prune command via ROS.

    Args:
        prune_pose_pub: ROS publisher object
        normalized_pos: Normalized prune command in range [0.0, 1.0]
    """
    # Scale normalized input [0.0, 1.0] to [0, 200]
    
    scaled_value = max(0, min(200, int(round(normalized_pos * 200))))
    print(f'sending messagee {scaled_value}')
    # Create and publish message
    msg = std_msgs.msg.Int16()
    msg.data = scaled_value
    prune_pose_pub.publish(msg)

def test_prune_loop():
    """Test routine to validate prune publisher and subscriber communication."""
    sub, pub = init_prune_communication()
    rospy.sleep(1.0)  # allow time for connection

    test_values = [0.2, 0.5, 0.8, 0]  # fully open, half closed, fully closed

    print("🔧 prune command test started...")
    try:
        for value in test_values:
            print(f"\n➡️  Sending prune command: {value:.2f}")
            publish_prune_command(pub, value)

            # Give time for physical or simulated system to respond
            rospy.sleep(2.0)

            feedback = get_normalized_prune_position(sub)
            print(f"📥 prune feedback (normalized): {feedback:.3f}")
    except rospy.ROSInterruptException:
        print("🛑 ROS interrupted.")
    except KeyboardInterrupt:
        print("🛑 Test manually stopped.")
    print("✅ prune test completed.")

if __name__ == "__main__":
    test_prune_loop()
