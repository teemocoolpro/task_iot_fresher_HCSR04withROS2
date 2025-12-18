#!/usr/bin/env python3
"""
Entry point để chạy node bằng: python3 -m esp32_sensor_bridge
"""

from esp32_sensor_bridge.udp_to_ros2_node import main

if __name__ == '__main__':
    main()


