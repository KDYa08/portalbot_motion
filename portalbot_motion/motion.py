import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from rclpy.lifecycle import LifecycleNode
from rclpy.lifecycle import State, TransitionCallbackReturn
from std_msgs.msg import String, Float32

import numpy as np
import math
import time

class Construction(LifecycleNode):
    def __init__(self):
        super().__init__('construction')
        self.get_logger().info('Lifecycle node created.')
        self.activate = False

    def on_configure(self, state: State):
        self.get_logger().info('Configuring...')

        self.topic_qos_profile = QoSProfile(depth=10)
        self.wing_publisher = self.create_lifecycle_publihser(Float32, '/xl330/command', self.topic_qos_profile)
        self.wing_command_subscriber = self.create_subscription(String, '/wing_motion', self.wing_motion, self.topic_qos_profile)
        self.wing_pos_subscriber = self.create_subscription(Float32, '/xl330/position', self.pos_update, self.topic_qos_profile)
        self.wing_pos = 0
        
        self.get_logger().info('Configuring Complete')
        return TransitionCallbackReturn.SUCCESS

    def on_activate(self, state: State):
        self.get_logger().info('Activating...')
        self.activate = True
        self.wing_publisher.on_activate(state)

        # 시작할 때 날개 닫힘
        msg = Float32()
        msg.data = -np.pi / 3
        self.wing_pos = -np.pi / 3
        self.wing_publisher.publish(msg)
        
        self.get_logger().info('Activating Complete')
        return super().on_activate(state)

    def on_deactivate(self, state: State):
        self.get_logger().info('Deactivating...')
        self.activate = False
        self.wing_publisher.on_deactivate(state)
        cv2.destroyAllWindows()
        
        self.get_logger().info('Deactivating Complete')
        return super().on_deactivate(state)
        
    def on_cleanup(self, state: State):
        self.get_logger().info('CleanUp...')
        self.destroy_publisher(self.wing_publisher)
        
        self.get_logger().info('CleanUp Complete')
        return super().on_cleanup(state)
    
    def on_shutdown(self, state: State):
        self.get_logger().info('Shutdowning...')
        self.activate = False
        self.destroy_publisher(self.wing_publisher)
        
        cv2.destroyAllWindows()
        self.get_logger().info('Shutdowning Complete')
        return super().on_shutdown(state)

    def pos_update(self, msg):
        pos = msg.data()
        self.wing_pos = pos
        
    def wing_motion(self, msg):
        self.motion = msg.data()
        while self.motion == "breath":
            for i in range(pos, 1.6, 0.05):
                msg = Float32()
                msg.data = i
                self.wing_publisher.publish(msg)
                if self.motion != "breath":
                    break
            time.sleep(1)
            for i in range(1.6, -1.0, -0.1):
                msg = Float32()
                msg.data = i
                self.wing_publisher.publish(msg)
                if self.motion != "breath":
                    break
            time.sleep(2)
            
        while self.motion == "heart":
            msg = Float32()
            msg.data = 1.6
            self.wing_publisher.publish(msg)
            time.sleep(0.5)
            msg.data = 0
            self.wing_publisher.publish(msg)
            time.sleep(1)
            
        if self.motion == "open":
            msg = Float32()
            msg.data = 1.6
            self.wing_publisher.publish(msg)
            
        if self.motion == "close":
            msg = Float32()
            msg.data = -1.0
            self.wing_publisher.publish(msg)
            
        if self.motion == "surprise":
            msg = Float32()
            msg.data = 1.6
            self.wing_publisher.publish(msg)
            time.sleep(1)
            for i in range(1.6, -1.0, -0.05):
                msg.data = i
                self.wing_publisher.publish(msg)
                if self.motion != "surprise":
                    break
                    
        if self.motion == "double open":
            pos_list = [-1.0, 0.0, -1.0, 1.6]
            msg = Float32()
            for i in pos_list:
                msg.data = i
                self.wing_publisher.publish(msg)
                time.sleep(0.5)
                if self.motion != "double open":
                    break
            
        if self.motion == "double close":
            pos_list = [1.6, 0.0, 1.6, -1.0]
            msg = Float32()
            for i in pos_list:
                msg.data = i
                self.wing_publisher.publish(msg)
                time.sleep(0.5)
                if self.motion != "double close":
                    break

def main(args=None):
    rclpy.init(args=args)
    node = Construction()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Keyboard Interrupt (SIGINT)')
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
