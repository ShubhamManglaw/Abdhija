import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class DepthSensorPublisher(Node):
    def __init__(self):
        super().__init__('sensor_publisher')
        self.publisher_ = self.create_publisher(Float32, '/auv/depth', 10)
        self.timer_period = 0.5
        self.timer = self.create_timer(self.timer_period, self.timer_callback)
        self.current_depth = 0.0

    def timer_callback(self):
        msg = Float32()
        msg.data = round(self.current_depth, 2)
        self.publisher_.publish(msg)
        self.get_logger().info(f'Publishing depth: {msg.data:.1f} m')
        if self.current_depth < 5.0:
            self.current_depth = min(5.0, self.current_depth + 0.1)


def main(args=None):
    rclpy.init(args=args)
    node = DepthSensorPublisher()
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
