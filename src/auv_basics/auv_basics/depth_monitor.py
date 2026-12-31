import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class DepthMonitor(Node):
    def __init__(self):
        super().__init__('depth_monitor')
        self.subscription = self.create_subscription(
            Float32,
            '/auv/depth',
            self.listener_callback,
            10
        )

    def listener_callback(self, msg):
        depth = msg.data
        self.get_logger().info(f'Received depth: {depth:.1f} m')
        if depth > 4.5:
            self.get_logger().error(f'CRITICAL: Depth exceeded 4.5 m ({depth:.1f} m)!')
        elif depth > 3.0:
            self.get_logger().warn(f'WARNING: Depth exceeded 3.0 m ({depth:.1f} m).')


def main(args=None):
    rclpy.init(args=args)
    node = DepthMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
