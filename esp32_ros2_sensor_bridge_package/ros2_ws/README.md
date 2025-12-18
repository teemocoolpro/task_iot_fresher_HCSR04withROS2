# ESP32 Sensor Bridge - ROS2 Jazzy

Package ROS2 để nhận dữ liệu từ ESP32 qua UDP và publish thành ROS2 topics.

## Yêu cầu

- Ubuntu 22.04 hoặc tương thích
- ROS2 Jazzy Jalisco
- Python 3.10+

## Cài đặt ROS2 Jazzy

```bash
cd /home/hung/hungtest
chmod +x install_ros2_jazzy.sh
./install_ros2_jazzy.sh
```

Hoặc cài đặt thủ công theo [hướng dẫn chính thức](https://docs.ros.org/en/jazzy/Installation.html).

## Cài đặt Package

1. Di chuyển vào workspace:
```bash
cd /home/hung/hungtest/ros2_ws
```

2. Source ROS2:
```bash
source /opt/ros/jazzy/setup.bash
```

3. Cài đặt dependencies:
```bash
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

4. Build package:
```bash
colcon build --packages-select esp32_sensor_bridge
```

5. Source workspace:
```bash
source install/setup.bash
```

## Sử dụng

### 1. Nạp code ESP32

Nạp file `esp32.cpp` vào ESP32 bằng Arduino IDE hoặc PlatformIO.

**Lưu ý quan trọng:** Trong file `esp32.cpp`, thay đổi IP address tại dòng 18:
```cpp
const char* udp_server_ip = "192.168.1.170";  // Thay bằng IP máy tính chạy ROS2
```

Để kiểm tra IP của máy tính:
```bash
ip addr show
# hoặc
hostname -I
```

### 2. Chạy ROS2 Node

Trong terminal mới, chạy:
```bash
cd /home/hung/hungtest/ros2_ws
source /opt/ros/jazzy/setup.bash
source install/setup.bash
ros2 run esp32_sensor_bridge udp_to_ros2
```

### 3. Kiểm tra Topics

Trong terminal khác:
```bash
source /opt/ros/jazzy/setup.bash
source /home/hung/hungtest/ros2_ws/install/setup.bash

# Xem danh sách topics
ros2 topic list

# Xem dữ liệu từ một sensor
ros2 topic echo /esp32/left_leg_front/distance
ros2 topic echo /esp32/left_leg_front/range
ros2 topic echo /esp32/any_obstacle

# Xem raw JSON data
ros2 topic echo /esp32/raw_data
```

## Cấu trúc Topics

Node sẽ publish các topics sau:

### Topics cho mỗi sensor (4 sensors):
- `/esp32/{sensor_name}/distance` - `std_msgs/Float32` - Khoảng cách (cm)
- `/esp32/{sensor_name}/detected` - `std_msgs/Bool` - Có phát hiện vật cản không
- `/esp32/{sensor_name}/range` - `sensor_msgs/Range` - Range message chuẩn ROS2

### Topics tổng hợp:
- `/esp32/any_obstacle` - `std_msgs/Bool` - Có bất kỳ vật cản nào không
- `/esp32/raw_data` - `std_msgs/String` - Raw JSON data từ ESP32

### Tên sensors:
- `left_leg_front`
- `left_leg_back`
- `right_leg_front`
- `right_leg_back`

## Cấu hình

Bạn có thể thay đổi UDP port bằng ROS2 parameters:

```bash
ros2 run esp32_sensor_bridge udp_to_ros2 --ros-args -p udp_port:=8888
```

Mặc định: `udp_port = 8888` (phải khớp với port trong code ESP32)

## Troubleshooting

### Node không nhận được dữ liệu:
1. Kiểm tra IP address trong `esp32.cpp` có đúng không
2. Kiểm tra firewall có chặn UDP port 8888 không:
   ```bash
   sudo ufw allow 8888/udp
   ```
3. Kiểm tra ESP32 có kết nối WiFi thành công không (xem Serial Monitor)
4. Kiểm tra ESP32 và máy tính có cùng mạng WiFi không

### Lỗi khi build:
```bash
# Cài đặt lại dependencies
rosdep update
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select esp32_sensor_bridge
```

## Cấu trúc Package

```
esp32_sensor_bridge/
├── package.xml
├── setup.py
├── setup.cfg
├── CMakeLists.txt
├── resource/
│   └── esp32_sensor_bridge
└── esp32_sensor_bridge/
    ├── __init__.py
    └── udp_to_ros2_node.py
```

## License

MIT


