import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from action.motor_controller import MotorController
from action.kappa_to_duties import calculator_duties

class ActionNode(Node):
    def __init__(self):
        super().__init__('action_node')
        self.motor = MotorController()
        self.subscriber = self.create_subscription(
            Float32,
            'kappa',
            self.kappa_callback,
            10
        )

    def kappa_callback(self, msg):
        right, left = calculator_duties(msg.data)
        self.motor.drive_wheels(right * 100, left * 100)

def main(args=None):
    rclpy.init(args=args)
    node = ActionNode()
    try:
        rclpy.spin(node)
    finally:
        node.motor.close()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
