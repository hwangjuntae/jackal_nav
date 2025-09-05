#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster
from sensor_msgs.msg import PointCloud2
import math

class TFBridge(Node):
    def __init__(self):
        super().__init__('tf_bridge')
        
        # Create a transform broadcaster
        self.tf_broadcaster = TransformBroadcaster(self)
        
        # Subscribe to point cloud to get synchronized timestamps
        self.pointcloud_sub = self.create_subscription(
            PointCloud2,
            '/point_cloud',
            self.pointcloud_callback,
            10
        )
        
        # Create a timer to publish transforms at 30 Hz
        self.timer = self.create_timer(1.0/30.0, self.publish_transforms)
        
        # Store the latest point cloud timestamp
        self.latest_timestamp = None
        
        self.get_logger().info('TF Bridge started - publishing sim_lidar frame')

    def pointcloud_callback(self, msg):
        # Store the latest point cloud timestamp for synchronization
        self.latest_timestamp = msg.header.stamp

    def publish_transforms(self):
        # Create transform from base_link to sim_lidar
        t = TransformStamped()
        
        # Use the latest point cloud timestamp if available, otherwise use current time
        if self.latest_timestamp is not None:
            t.header.stamp = self.latest_timestamp
        else:
            t.header.stamp = self.get_clock().now().to_msg()
            
        t.header.frame_id = 'base_link'
        t.child_frame_id = 'sim_lidar'
        
        # Set transform (assuming lidar is mounted on top of the robot)
        # You can adjust these values based on your robot's configuration
        t.transform.translation.x = 0.0
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.2  # 20cm above base_link
        
        # No rotation (identity quaternion)
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = 1.0
        
        # Send the transform
        self.tf_broadcaster.sendTransform(t)

def main(args=None):
    rclpy.init(args=args)
    
    tf_bridge = TFBridge()
    
    try:
        rclpy.spin(tf_bridge)
    except KeyboardInterrupt:
        pass
    finally:
        tf_bridge.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
