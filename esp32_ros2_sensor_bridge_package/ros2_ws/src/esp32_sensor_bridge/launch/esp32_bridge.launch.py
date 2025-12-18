#!/usr/bin/env python3
"""
Launch file cho ESP32 Sensor Bridge
"""

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    # Khai báo tham số
    udp_port_arg = DeclareLaunchArgument(
        'udp_port',
        default_value='8888',
        description='UDP port để lắng nghe dữ liệu từ ESP32'
    )
    
    udp_buffer_size_arg = DeclareLaunchArgument(
        'udp_buffer_size',
        default_value='1024',
        description='Kích thước buffer UDP'
    )
    
    # Node ESP32 Sensor Bridge
    esp32_bridge_node = Node(
        package='esp32_sensor_bridge',
        executable='udp_to_ros2',
        name='esp32_sensor_bridge',
        output='screen',
        parameters=[{
            'udp_port': LaunchConfiguration('udp_port'),
            'udp_buffer_size': LaunchConfiguration('udp_buffer_size'),
        }]
    )
    
    return LaunchDescription([
        udp_port_arg,
        udp_buffer_size_arg,
        esp32_bridge_node,
    ])


