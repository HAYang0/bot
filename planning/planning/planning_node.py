import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from pp_module import PurePursuitController
import numpy as np

class PlannerNode(Node):
    def __init__(self):
        super().__init__('planner_node')

        self.pp = PurePursuitController(0.35)
        self.latest_path = None

        self.publisher = self.create_publisher(Float32, 'curvature', 10)
        self.timer = self.create_timer(0.1, self.timer_callback)

    def timer_callback(self):
        if self.latest_path is None or len(self.latest_path) == 0:
            kappa = 0.0
        else:
            kappa = self.pp.get_curvature(np.asarray(self.latest_path, dtype=float))
        
        msg = Float32()
        msg.data = float(kappa)
        self.publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = PlannerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
