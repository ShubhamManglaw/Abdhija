from auv_interfaces.srv import GetDepth
from rcl_interfaces.msg import SetParametersResult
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
        self.service = self.create_service(
            GetDepth,
            '/auv/get_depth',
            self.get_depth_callback
        )
        self.latest_depth = None
        self.declare_parameter('warning_depth_m', 3.0)
        self.declare_parameter('critical_depth_m', 4.5)

        self.warning_depth_m = self.get_parameter('warning_depth_m').value
        self.critical_depth_m = self.get_parameter('critical_depth_m').value
        problem = self.find_limit_problem(self.warning_depth_m, self.critical_depth_m)
        if problem:
            raise ValueError(problem)

        self.add_on_set_parameters_callback(self.on_parameter_change)

    def find_limit_problem(self, warning, critical):
        # Returns a reason if the limits are unsafe, or '' if they are fine.
        if warning >= critical:
            return (
                f'warning_depth_m ({warning}) must be below '
                f'critical_depth_m ({critical})'
            )
        if warning <= 0.0:
            return f'warning_depth_m ({warning}) must be positive'
        return ''

    def on_parameter_change(self, params):
        # ROS calls this before accepting a change made while running.
        new_warning = self.warning_depth_m
        new_critical = self.critical_depth_m
        for param in params:
            if param.name == 'warning_depth_m':
                new_warning = param.value
            elif param.name == 'critical_depth_m':
                new_critical = param.value

        problem = self.find_limit_problem(new_warning, new_critical)
        if problem:
            return SetParametersResult(successful=False, reason=problem)

        self.warning_depth_m = new_warning
        self.critical_depth_m = new_critical
        return SetParametersResult(successful=True)

    def listener_callback(self, msg):
        self.latest_depth = msg.data
        self.get_logger().info(
            f'Received depth: '
            f'{self.latest_depth:.1f} m'
        )
        if self.latest_depth > self.critical_depth_m:
            self.get_logger().error(
                f'CRITICAL: Depth exceeded {self.critical_depth_m}'
                f' m ({self.latest_depth:.1f} m)!'
            )
        elif self.latest_depth > self.warning_depth_m:
            self.get_logger().warn(
                f'WARNING: Depth exceeded {self.warning_depth_m}'
                f' m ({self.latest_depth:.1f} m).'
            )

    def get_depth_callback(self, request, response):
        if self.latest_depth is None:
            response.success = False
            response.message = 'No depth data available yet'
        else:
            response.success = True
            response.message = f'{self.latest_depth:.1f} m'
            response.depth_m = self.latest_depth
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
