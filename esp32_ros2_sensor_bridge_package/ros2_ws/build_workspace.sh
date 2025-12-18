#!/bin/bash
# Script build ROS2 workspace

echo "========================================="
echo "Build ROS2 Workspace"
echo "========================================="

cd "$(dirname "$0")"

# Kiểm tra ROS2
if [ -z "$ROS_DISTRO" ]; then
    echo "ROS2 chưa được source. Đang tìm ROS2..."
    
    if [ -f /opt/ros/humble/setup.bash ]; then
        echo "Tìm thấy ROS2 Humble"
        source /opt/ros/humble/setup.bash
    elif [ -f /opt/ros/jazzy/setup.bash ]; then
        echo "Tìm thấy ROS2 Jazzy"
        source /opt/ros/jazzy/setup.bash
    else
        echo "ERROR: Không tìm thấy ROS2!"
        echo "Vui lòng cài đặt ROS2 hoặc source thủ công:"
        echo "  source /opt/ros/humble/setup.bash"
        exit 1
    fi
fi

echo "ROS_DISTRO: $ROS_DISTRO"
echo ""

# Cài đặt dependencies
echo "1. Cài đặt dependencies..."
rosdep update
rosdep install --from-paths src --ignore-src -r -y

# Build
echo ""
echo "2. Build workspace..."
colcon build --packages-select esp32_sensor_bridge

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================="
    echo "Build thành công!"
    echo "========================================="
    echo ""
    echo "Để chạy node, sử dụng:"
    echo "  source install/setup.bash"
    echo "  ros2 run esp32_sensor_bridge udp_to_ros2"
    echo ""
    echo "Hoặc dùng launch file:"
    echo "  ros2 launch esp32_sensor_bridge esp32_bridge.launch.py"
    echo ""
else
    echo ""
    echo "========================================="
    echo "Build thất bại!"
    echo "========================================="
    exit 1
fi


