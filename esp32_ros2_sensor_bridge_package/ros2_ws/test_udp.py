#!/usr/bin/env python3
"""
Script test UDP để giả lập ESP32 gửi dữ liệu
Dùng để kiểm tra ROS2 node có nhận được dữ liệu không
"""

import socket
import json
import time
import sys

# Cấu hình
UDP_IP = "127.0.0.1"  # localhost
UDP_PORT = 8888

def create_test_data():
    """Tạo dữ liệu test giống ESP32"""
    data = {
        "timestamp": time.time(),
        "sensors": {
            "left_leg_front": {
                "distance": 25.5,
                "raw_distance": 25.5,
                "detected": True
            },
            "left_leg_back": {
                "distance": 150.0,
                "raw_distance": 150.0,
                "detected": False
            },
            "right_leg_front": {
                "distance": 45.0,
                "raw_distance": 45.0,
                "detected": False
            },
            "right_leg_back": {
                "distance": 200.0,
                "raw_distance": 200.0,
                "detected": False
            }
        },
        "obstacles": [
            {
                "location": "left_leg_front",
                "distance": 25.5
            }
        ],
        "any_obstacle": True
    }
    return data

def main():
    print(f"Gửi dữ liệu test tới {UDP_IP}:{UDP_PORT}")
    print("Nhấn Ctrl+C để dừng")
    print()
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    try:
        count = 0
        while True:
            data = create_test_data()
            data["timestamp"] = time.time()
            
            # Thay đổi giá trị để test
            data["sensors"]["left_leg_front"]["distance"] = 20 + (count % 50)
            data["sensors"]["left_leg_front"]["detected"] = data["sensors"]["left_leg_front"]["distance"] < 30
            
            json_str = json.dumps(data)
            sock.sendto(json_str.encode('utf-8'), (UDP_IP, UDP_PORT))
            
            count += 1
            if count % 10 == 0:
                print(f"Đã gửi {count} packets...")
            
            time.sleep(0.05)  # 20Hz giống ESP32
            
    except KeyboardInterrupt:
        print("\nĐã dừng!")
    finally:
        sock.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        UDP_IP = sys.argv[1]
    if len(sys.argv) > 2:
        UDP_PORT = int(sys.argv[2])
    
    main()


