# ESP32 Sensor Bridge - ROS2 Package

## Cấu trúc thư mục

```
.
├── esp32.cpp                          # Code ESP32 (nạp vào board)
└── ros2_ws/                           # ROS2 workspace
    ├── src/
    │   └── esp32_sensor_bridge/       # ROS2 package
    │       ├── package.xml
    │       ├── setup.py
    │       ├── CMakeLists.txt
    │       ├── launch/
    │       └── esp32_sensor_bridge/
    │           └── udp_to_ros2_node.py
    ├── build_workspace.sh             # Script build
    └── README.md                      # Hướng dẫn chi tiết
```

## Yêu cầu

- Ubuntu 22.04
- ROS2 Humble Hawksbill
- Python 3.10+

## Cài đặt và sử dụng

### 1. Cài ROS2 Humble (nếu chưa có)
Xem hướng dẫn: https://docs.ros.org/en/humble/Installation.html

### 2. Build workspace
```bash
cd ros2_ws
./build_workspace.sh
```

### 3. Nạp code ESP32
- Mở `esp32.cpp` trong Arduino IDE hoặc PlatformIO
- Cập nhật IP address tại dòng 18 (IP máy tính chạy ROS2)
- Nạp vào ESP32

### 4. Chạy ROS2 node
```bash
cd ros2_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
python3 -m esp32_sensor_bridge.udp_to_ros2_node
```

### 5. Kiểm tra topics
```bash
ros2 topic list
ros2 topic echo /esp32/left_leg_front/distance
```

Xem chi tiết trong: `ros2_ws/README.md`
