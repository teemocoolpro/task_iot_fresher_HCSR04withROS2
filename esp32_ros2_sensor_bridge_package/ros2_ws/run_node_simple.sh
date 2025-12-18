#!/bin/bash
# Script chạy node đơn giản

cd "$(dirname "$0")"

# Source ROS2
if [ -z "$ROS_DISTRO" ]; then
    if [ -f /opt/ros/humble/setup.bash ]; then
        source /opt/ros/humble/setup.bash
    elif [ -f /opt/ros/jazzy/setup.bash ]; then
        source /opt/ros/jazzy/setup.bash
    fi
fi

# Source workspace
if [ -f install/setup.bash ]; then
    source install/setup.bash
fi

# Chạy node bằng Python module
echo "Chạy ESP32 Sensor Bridge node..."
python3 -m esp32_sensor_bridge.udp_to_ros2_node


