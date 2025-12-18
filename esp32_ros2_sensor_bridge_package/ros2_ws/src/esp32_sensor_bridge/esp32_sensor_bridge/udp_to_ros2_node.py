#!/usr/bin/env python3
"""
ROS2 Node để nhận dữ liệu từ ESP32 qua UDP và publish thành ROS2 topics
"""

import socket
import json
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, Bool, Header, String
from sensor_msgs.msg import Range
from geometry_msgs.msg import Point


class ESP32SensorBridge(Node):
    """Node nhận dữ liệu UDP từ ESP32 và publish ROS2 topics"""
    
    def __init__(self):
        super().__init__('esp32_sensor_bridge')
        
        # Tham số UDP
        self.declare_parameter('udp_port', 8888)
        self.declare_parameter('udp_buffer_size', 1024)
        self.udp_port = self.get_parameter('udp_port').value
        self.buffer_size = self.get_parameter('udp_buffer_size').value
        
        # Tạo UDP socket
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.udp_socket.bind(('0.0.0.0', self.udp_port))
        self.udp_socket.settimeout(0.1)  # Non-blocking với timeout 0.1s
        
        self.get_logger().info(f'Đang lắng nghe UDP trên port {self.udp_port}')
        
        # Dictionary để map tên cảm biến sang tiếng Việt
        self.sensor_names_vi = {
            'left_leg_front': 'Chân trái phía trước',
            'left_leg_back': 'Chân trái phía sau',
            'right_leg_front': 'Chân phải phía trước',
            'right_leg_back': 'Chân phải phía sau'
        }
        
        # Tạo publishers cho từng cảm biến
        self._sensor_publishers = {}
        sensor_names = ['left_leg_front', 'left_leg_back', 'right_leg_front', 'right_leg_back']
        
        for sensor_name in sensor_names:
            # Publish khoảng cách (Float32)
            self._sensor_publishers[f'{sensor_name}/distance'] = self.create_publisher(
                Float32, f'/esp32/{sensor_name}/distance', 10)
            
            # Publish trạng thái phát hiện vật cản (Bool)
            self._sensor_publishers[f'{sensor_name}/detected'] = self.create_publisher(
                Bool, f'/esp32/{sensor_name}/detected', 10)
            
            # Publish Range message (chuẩn ROS2)
            self._sensor_publishers[f'{sensor_name}/range'] = self.create_publisher(
                Range, f'/esp32/{sensor_name}/range', 10)
        
        # Publish tổng hợp
        self.pub_any_obstacle = self.create_publisher(
            Bool, '/esp32/any_obstacle', 10)
        
        self.pub_raw_json = self.create_publisher(
            String, '/esp32/raw_data', 10)
        
        # Timer để đọc UDP
        self.timer = self.create_timer(0.01, self.read_udp_data)  # 100Hz
        
        self.get_logger().info('ESP32 Sensor Bridge node đã khởi động!')
    
    def read_udp_data(self):
        """Đọc dữ liệu UDP và publish ROS2 topics"""
        try:
            data, addr = self.udp_socket.recvfrom(self.buffer_size)
            json_str = data.decode('utf-8')
            
            # Publish raw JSON
            raw_msg = String()
            raw_msg.data = json_str
            self.pub_raw_json.publish(raw_msg)
            
            # Parse JSON
            try:
                json_data = json.loads(json_str)
                self.process_sensor_data(json_data)
            except json.JSONDecodeError as e:
                self.get_logger().warn(f'Lỗi parse JSON: {e}')
                
        except socket.timeout:
            # Không có dữ liệu, bỏ qua
            pass
        except Exception as e:
            self.get_logger().error(f'Lỗi đọc UDP: {e}')
    
    def process_sensor_data(self, data):
        """Xử lý dữ liệu sensor và publish ROS2 topics"""
        try:
            # Lấy dữ liệu sensors
            sensors = data.get('sensors', {})
            timestamp = data.get('timestamp', 0.0)
            any_obstacle = data.get('any_obstacle', False)
            
            # Publish any_obstacle
            obstacle_msg = Bool()
            obstacle_msg.data = any_obstacle
            self.pub_any_obstacle.publish(obstacle_msg)
            
            # Xử lý từng sensor
            sensor_names = ['left_leg_front', 'left_leg_back', 
                          'right_leg_front', 'right_leg_back']
            
            # Lưu danh sách cảm biến phát hiện vật cản
            detected_sensors = []
            
            for sensor_name in sensor_names:
                sensor_data = sensors.get(sensor_name, {})
                distance = sensor_data.get('distance')
                detected = sensor_data.get('detected', False)
                
                # Publish distance (Float32)
                if distance is not None:
                    distance_msg = Float32()
                    distance_msg.data = float(distance)
                    self._sensor_publishers[f'{sensor_name}/distance'].publish(distance_msg)
                
                # Publish detected (Bool)
                detected_msg = Bool()
                detected_msg.data = bool(detected)
                self._sensor_publishers[f'{sensor_name}/detected'].publish(detected_msg)
                
                # Lưu thông tin cảm biến phát hiện vật cản
                if detected and distance is not None:
                    sensor_name_vi = self.sensor_names_vi.get(sensor_name, sensor_name)
                    detected_sensors.append({
                        'name_vi': sensor_name_vi,
                        'distance': float(distance)
                    })
                
                # Publish Range message (chuẩn ROS2)
                range_msg = Range()
                range_msg.header.stamp = self.get_clock().now().to_msg()
                range_msg.header.frame_id = f'/{sensor_name}'
                
                if distance is not None:
                    range_msg.range = float(distance) / 100.0  # Chuyển cm sang m
                    range_msg.min_range = 0.02  # 2cm
                    range_msg.max_range = 4.0   # 400cm
                    range_msg.field_of_view = 0.2618  # ~15 độ (ước tính)
                    range_msg.radiation_type = Range.ULTRASOUND
                else:
                    range_msg.range = float('inf')  # Không phát hiện
                    range_msg.min_range = 0.02
                    range_msg.max_range = 4.0
                    range_msg.field_of_view = 0.2618
                    range_msg.radiation_type = Range.ULTRASOUND
                
                self._sensor_publishers[f'{sensor_name}/range'].publish(range_msg)
            
            # Log chi tiết cảm biến nào phát hiện vật cản
            if any_obstacle and detected_sensors:
                for sensor_info in detected_sensors:
                    self.get_logger().warn(
                        f'⚠️ PHÁT HIỆN VẬT CẢN: {sensor_info["name_vi"]} - '
                        f'Khoảng cách: {sensor_info["distance"]:.1f} cm'
                    )
                
        except Exception as e:
            self.get_logger().error(f'Lỗi xử lý dữ liệu: {e}')
    
    def destroy_node(self):
        """Cleanup khi node bị shutdown"""
        if self.udp_socket:
            self.udp_socket.close()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ESP32SensorBridge()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

