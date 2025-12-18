from setuptools import setup
import os
from glob import glob

package_name = 'esp32_sensor_bridge'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='User',
    maintainer_email='user@example.com',
    description='ROS2 bridge để nhận dữ liệu từ ESP32 HC-SR04 sensors qua UDP',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'udp_to_ros2 = esp32_sensor_bridge.udp_to_ros2_node:main',
        ],
    },
)

