import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from pp_module import PurePursuitController

class PlannerNode(Node):
    def __init__(self):
        super().__init__('planner_node')

        self.pp = PurePursuitController(0.35)

        self.publisher = self.create_publisher(Float32MultiArray, 'wheel_pwm_duties', 10)
        timer_period = 1.0
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        msg = Float32MultiArray()
        msg.data = []
        self.publisher_.publish(msg)
        self.get_logger().info(f"Published: {msg.data}")

def main(args=None):
    rclpy.init(args=args)
    node = PlannerNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
