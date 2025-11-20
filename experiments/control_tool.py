# Imports
import rospy
import std_msgs.msg
from prune_sub import PruneSubscriber

# Main
def main():
    # Set up pruning sub and pub
    prune_pose_sub = PruneSubscriber()
    prune_pose_pub = rospy.Publisher('/prune_command', std_msgs.msg.Int16, queue_size=10)
    
    # Get latest position of pruning tool
    raw_prune_pos = prune_pose_sub.get_latest_position()
    
    # Publish a message
    # Prepare to send message
    msg = std_msgs.msg.Int16()
    
    msg.data = 200
    prune_pose_pub.publish(msg)

# Init Main
if __name__ == "__main__":
    main()