import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from std_srvs.srv import Trigger


class DepthMonitor(Node):
    def __init__(self):
        super().__init__('depth_monitor')
        self.subscription = self.create_subscription(
            Float32,
            '/auv/depth',
            self.listener_callback,
            10
        )
        self.service = self.create_service(
            Trigger,
            '/auv/get_depth',
            self.get_depth_callback
        )
        self.latest_depth = None

    def listener_callback(self, msg):
        self.latest_depth = msg.data
        self.get_logger().info(f'Received depth: {self.latest_depth:.1f} m')
        if self.latest_depth > 4.5:
            self.get_logger().error(f'CRITICAL: Depth exceeded 4.5 m ({self.latest_depth:.1f} m)!')
        elif self.latest_depth > 3.0:
            self.get_logger().warn(f'WARNING: Depth exceeded 3.0 m ({self.latest_depth:.1f} m).')

    def get_depth_callback(self, request, response):
        # TODO 3: if there is no depth yet, set success to False and say why
        if self.latest_depth is None:
            response.success = False
            response.message = 'No depth data available yet'
        # TODO 4: otherwise, set success to True and put the depth in message
        else:
            response.success = True
            response.message = f'{self.latest_depth:.1f} m'
        return response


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
