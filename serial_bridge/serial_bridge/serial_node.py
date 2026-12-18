import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import serial
import threading

class SerialWriter(Node):
    def __init__(self):
        super().__init__('serial_writer')

        self.ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=0.1)
        self.v = 1600
        self.publisher = self.create_publisher(
            String,
            '/receive_serial',
            10
        )

        self.subscription = self.create_subscription(
            String,
            '/serial_data',
            self.send_data,
            10
        )

        self.thread = threading.Thread(target=self.receive, daemon=True)
        self.thread.start()
    
    def send_data(self, msg):
        if msg.data=="START":
            d=min(1800,self.v)
            if self.v<1800:
                self.v+=1
            values = [d, d, d, d, d, d]
            command = "M " + " ".join(map(str, values)) + "\n"
            self.ser.write(command.encode())
        elif msg.data=="STOP":
            d=self.v
            if self.v!=1500:
                self.v-=1
            values = [d, d, d, d, d, d]
            command = "M " + " ".join(map(str, values)) + "\n"
            self.ser.write(command.encode())
        elif msg.data=="KILL":
            self.v=1500
            self.ser.write(b'M 1500 1500 1500 1500 1500 1500\n')
        self.get_logger().info(f'Sent: {msg.data}')

    def receive(self):
        while rclpy.ok():
            try:
                data = self.ser.readline().decode('utf-8', errors='replace').strip()
                if data:
                    msg = String()
                    msg.data = data
                    self.publisher.publish(msg)
            except Exception as e:
                self.get_logger().error(str(e))
                break

def main(args=None):
    rclpy.init(args=args)
    node = SerialWriter()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.ser.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
