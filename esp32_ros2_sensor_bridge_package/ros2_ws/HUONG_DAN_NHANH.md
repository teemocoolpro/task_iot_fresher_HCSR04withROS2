# Hướng Dẫn Nhanh - ESP32 Sensor Bridge

## 1. Build Workspace

```bash
cd /home/hung/hungtest/ros2_ws
./build_workspace.sh
```

Hoặc build thủ công:
```bash
source /opt/ros/humble/setup.bash  # hoặc jazzy
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select esp32_sensor_bridge
source install/setup.bash
```

## 2. Cấu hình ESP32

Trong file `esp32.cpp`, đảm bảo IP address đúng:
```cpp
const char* udp_server_ip = "192.168.1.XXX";  // IP máy tính chạy ROS2
```

Kiểm tra IP máy tính:
```bash
hostname -I
```

## 3. Chạy ROS2 Node

**Cách 1: Dùng script**
```bash
cd /home/hung/hungtest/ros2_ws
./run_node.sh
```

**Cách 2: Chạy trực tiếp**
```bash
source /opt/ros/humble/setup.bash
source /home/hung/hungtest/ros2_ws/install/setup.bash
ros2 run esp32_sensor_bridge udp_to_ros2
```

**Cách 3: Dùng launch file**
```bash
source /opt/ros/humble/setup.bash
source /home/hung/hungtest/ros2_ws/install/setup.bash
ros2 launch esp32_sensor_bridge esp32_bridge.launch.py
```

**Với tham số tùy chỉnh:**
```bash
ros2 launch esp32_sensor_bridge esp32_bridge.launch.py udp_port:=8888
```

## 4. Kiểm tra Topics

Mở terminal mới:
```bash
source /opt/ros/humble/setup.bash
source /home/hung/hungtest/ros2_ws/install/setup.bash

# Xem danh sách topics
ros2 topic list

# Xem dữ liệu từ sensor
ros2 topic echo /esp32/left_leg_front/distance
ros2 topic echo /esp32/left_leg_front/range
ros2 topic echo /esp32/any_obstacle

# Xem raw JSON
ros2 topic echo /esp32/raw_data

# Xem tốc độ publish
ros2 topic hz /esp32/left_leg_front/distance
```

## 5. Test UDP (Không cần ESP32)

Để test ROS2 node mà không cần ESP32:
```bash
cd /home/hung/hungtest/ros2_ws
python3 test_udp.py
```

Script này sẽ gửi dữ liệu test qua UDP để kiểm tra node hoạt động.

## 6. Danh Sách Topics

Node sẽ publish các topics sau:

### Topics cho mỗi sensor (4 sensors):
- `/esp32/left_leg_front/distance` - `std_msgs/Float32` (cm)
- `/esp32/left_leg_front/detected` - `std_msgs/Bool`
- `/esp32/left_leg_front/range` - `sensor_msgs/Range`
- Tương tự cho: `left_leg_back`, `right_leg_front`, `right_leg_back`

### Topics tổng hợp:
- `/esp32/any_obstacle` - `std_msgs/Bool`
- `/esp32/raw_data` - `std_msgs/String` (JSON gốc)

## 7. Xử Lý Lỗi

### Node không nhận được dữ liệu:
1. Kiểm tra firewall:
   ```bash
   sudo ufw allow 8888/udp
   ```

2. Kiểm tra ESP32 kết nối WiFi (xem Serial Monitor)

3. Kiểm tra IP address trong `esp32.cpp`

4. Test với script test_udp.py

### Build lỗi:
```bash
rosdep update
rosdep install --from-paths src --ignore-src -r -y
colcon build --packages-select esp32_sensor_bridge --symlink-install
```

## 8. Cấu Trúc Files

```
ros2_ws/
├── build_workspace.sh       # Script build tự động
├── run_node.sh              # Script chạy node
├── test_udp.py              # Script test UDP
├── src/
│   └── esp32_sensor_bridge/
│       ├── package.xml
│       ├── setup.py
│       ├── CMakeLists.txt
│       ├── launch/
│       │   └── esp32_bridge.launch.py
│       └── esp32_sensor_bridge/
│           ├── __init__.py
│           └── udp_to_ros2_node.py
└── install/
    └── setup.bash           # Source sau khi build
```


