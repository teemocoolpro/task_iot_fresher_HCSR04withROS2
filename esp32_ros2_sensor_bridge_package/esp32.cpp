/*
 * ESP32 Code cho HC-SR04 - Phiên bản UDP
 * Đọc 4 cảm biến HC-SR04 và gửi dữ liệu qua UDP
 * Đơn giản hơn MQTT - không cần broker!
 */

 #include <Arduino.h>
 #include <WiFi.h>
 #include <WiFiUdp.h>
 #include <ArduinoJson.h>
 #include <algorithm>  // Để sử dụng std::sort cho lọc trung vị
  
 // Thông tin kết nối Wi-Fi
 const char* ssid = "Me Select S";
 const char* password = "me.select";
  
 // Thông tin UDP Server (máy tính chạy ROS2)
 const char* udp_server_ip = "192.168.1.170";  // IP máy tính chạy ROS2
 const int udp_server_port = 8888;               // Port UDP
  
 // Khai báo các chân GPIO cho cảm biến HC-SR04
 const int triggerPinLeftFront = 5;
 const int echoPinLeftFront = 18;
 const int triggerPinLeftBack = 25;
 const int echoPinLeftBack = 26;
  
 const int triggerPinRightFront = 22;
 const int echoPinRightFront = 23;
 const int triggerPinRightBack = 32;
 const int echoPinRightBack = 33;
  
 // Cấu hình
 const int safetyThreshold = 30;  // Ngưỡng an toàn (cm)
 const int updateInterval = 50;    // 50ms = 20Hz update rate
 const int numSamples = 5;         // Số mẫu cho median filter
 const unsigned long timeoutUs = 30000;  // Timeout 30ms
  
 // Struct cho cảm biến
 struct Sensor {
   int trigPin;
   int echoPin;
   const char* name;
 };
  
 // Khởi tạo cảm biến
 Sensor sensors[4] = {
   {triggerPinLeftFront, echoPinLeftFront, "left_leg_front"},
   {triggerPinLeftBack, echoPinLeftBack, "left_leg_back"},
   {triggerPinRightFront, echoPinRightFront, "right_leg_front"},
   {triggerPinRightBack, echoPinRightBack, "right_leg_back"}
 };
  
 // UDP object
 WiFiUDP udp;
  
 // Hàm thiết lập kết nối Wi-Fi
 void setup_wifi() {
   delay(10);
   Serial.println();
   Serial.print("Đang kết nối Wi-Fi...");
   WiFi.begin(ssid, password);
   
   int attempts = 0;
   while (WiFi.status() != WL_CONNECTED && attempts < 20) {
     delay(500);
     Serial.print(".");
     attempts++;
   }
   
   if (WiFi.status() == WL_CONNECTED) {
     Serial.println();
     Serial.println("Kết nối Wi-Fi thành công");
     Serial.print("IP ESP32: ");
     Serial.println(WiFi.localIP());
     Serial.print("Gửi UDP tới: ");
     Serial.print(udp_server_ip);
     Serial.print(":");
     Serial.println(udp_server_port);
   } else {
     Serial.println();
     Serial.println("Kết nối Wi-Fi thất bại!");
   }
 }
  
 // Hàm đo khoảng cách từ cảm biến siêu âm với lọc nhiễu trung vị
 float measureDistance(int triggerPin, int echoPin) {
   int samples[numSamples];
   
   for (int i = 0; i < numSamples; i++) {
     // Phát xung trigger
     digitalWrite(triggerPin, LOW);
     delayMicroseconds(2);
     digitalWrite(triggerPin, HIGH);
     delayMicroseconds(10);
     digitalWrite(triggerPin, LOW);
     
     // Đo thời gian echo
     long duration = pulseIn(echoPin, HIGH, timeoutUs);
     
     if (duration == 0) {
       // Timeout hoặc không có echo
       samples[i] = -1;
     } else {
       // Vận tốc âm thanh = 343 m/s = 0.0343 cm/us
      // Khoảng cách = (thời gian × vận tốc) / 2
      samples[i] = (duration * 0.0343) / 2.0;
    }
    
    delay(10);  // Chờ ngắn giữa các lần đo
  }
  
  // Sắp xếp mảng để lấy trung vị
  std::sort(samples, samples + numSamples);
  
  // Lọc bỏ giá trị -1 (lỗi) và lấy trung vị
  int validCount = 0;
  int validSamples[numSamples];
  for (int i = 0; i < numSamples; i++) {
    if (samples[i] > 0 && samples[i] < 400) {  // Giá trị hợp lệ: 2-400cm
      validSamples[validCount] = samples[i];
      validCount++;
    }
  }
  
  if (validCount == 0) {
    return -1;  // Không có giá trị hợp lệ
  }
  
  // Trả về trung vị của các giá trị hợp lệ
  if (validCount % 2 == 0) {
    return (validSamples[validCount/2 - 1] + validSamples[validCount/2]) / 2.0;
  } else {
    return validSamples[validCount/2];
  }
}
 
// Hàm setup: Khởi tạo ban đầu
void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("ESP32 HC-SR04 Bridge - UDP Version");
  Serial.println("Gửi dữ liệu qua UDP");
  
  // Khởi tạo các chân GPIO
  for (int i = 0; i < 4; i++) {
    pinMode(sensors[i].trigPin, OUTPUT);
    pinMode(sensors[i].echoPin, INPUT);
    digitalWrite(sensors[i].trigPin, LOW);
  }
  
  setup_wifi();  // Kết nối Wi-Fi
  
  if (WiFi.status() == WL_CONNECTED) {
    udp.begin(udp_server_port + 1);  // Port local cho ESP32
  }
  
  delay(1000);
}
 
// Hàm loop: Vòng lặp chính
void loop() {
  // Kiểm tra kết nối Wi-Fi
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("Mất kết nối Wi-Fi, đang kết nối lại...");
    setup_wifi();
    delay(1000);
    return;
  }
  
  // Tạo JSON document
  StaticJsonDocument<512> doc;
  doc["timestamp"] = millis() / 1000.0;  // Timestamp (giây)
  
  JsonObject sensorsObj = doc.createNestedObject("sensors");
  JsonArray obstaclesArray = doc.createNestedArray("obstacles");
  bool anyObstacle = false;
  
  // Đọc từng cảm biến
  for (int i = 0; i < 4; i++) {
    float distance = measureDistance(sensors[i].trigPin, sensors[i].echoPin);
    
    // Tạo object cho cảm biến
    JsonObject sensorObj = sensorsObj.createNestedObject(sensors[i].name);
    
    if (distance > 0 && distance < 400) {
      sensorObj["distance"] = distance;
      sensorObj["raw_distance"] = distance;  // Trong trường hợp này raw = filtered
      sensorObj["detected"] = (distance < safetyThreshold);
      
      // Nếu phát hiện vật cản, thêm vào mảng obstacles
      if (distance < safetyThreshold) {
        anyObstacle = true;
        JsonObject obstacle = obstaclesArray.createNestedObject();
        obstacle["location"] = sensors[i].name;
        obstacle["distance"] = distance;
      }
    } else {
      // Giá trị không hợp lệ
      sensorObj["distance"] = nullptr;
      sensorObj["raw_distance"] = nullptr;// Tính khoảng cách (cm)
      sensorObj["detected"] = false;
    }
  }
  
  doc["any_obstacle"] = anyObstacle;
  
  // Serialize JSON
  char buffer[512];
  serializeJson(doc, buffer);
  
  // Gửi qua UDP
  udp.beginPacket(udp_server_ip, udp_server_port);
  udp.write((uint8_t*)buffer, strlen(buffer));
  udp.endPacket();
  
  // Log cảnh báo nếu phát hiện vật cản
  if (anyObstacle) {
    Serial.print("⚠️ VẬT CẢN PHÁT HIỆN: ");
    serializeJson(obstaclesArray, Serial);
    Serial.println();
  }
  
  delay(updateInterval);  // 50ms = 20Hz
}