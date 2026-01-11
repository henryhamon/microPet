# µPet ESP32 Family Edition 🐾

An advanced, open-source Virtual Pet for ESP32-S3 running MicroPython. 
Features **Bitzee-like motion controls** and a unique **Family MQTT Module** for real-world tasks and rewards.

## 🌟 Features
* **Offline Core:** Complex pet state (Hunger, Happiness, Energy, Evolution).
* **Motion Control:** Shake to play, Tilt to interact (MPU6050).
* **Family Module:** Parents set tasks via MQTT -> Child completes -> Parents approve -> Pet gets Gems!
* **Procedural UI:** Runs on SSD1306 OLED without needing heavy asset files.
* **Persistence:** Autosaves state to flash memory.

## 🛠 Hardware Required
* **MCU:** ESP32-S3 (or standard ESP32).
* **Display:** 0.96" OLED I2C (SSD1306).
* **Sensor:** MPU6050 Accelerometer/Gyro.
* **Controls:** 3-4 Tactile Buttons.

## 🔌 Wiring (Default)
| Component | Pin (ESP32) |
| :--- | :--- |
| **SDA (OLED+MPU)** | 21 |
| **SCL (OLED+MPU)** | 22 |
| **Button A (Select)** | 15 |
| **Button B (Back)** | 4 |
| **Button Menu** | 5 |

## 🚀 Installation
1.  Flash **MicroPython** to your ESP32.
2.  Edit `config.json` with your WiFi and MQTT Broker details.
3.  Upload all files to the device (using `mpremote`, Thonny, or pymakr).
    * *Note:* Ensure `umqtt.simple` is available on your MicroPython build (standard on ESP32-S3 libs).
4.  Reset board.

## 👨‍👩‍👧‍👦 How to use Family Mode
1.  Connect ESP32 to WiFi.
2.  **Parent:** Sends MQTT message to `uPet/family/pet_alpha_01/tasks/pending`:
    * Payload: `["Clean Room", "Homework"]`
3.  **Child:** Goes to Menu -> Tasks -> Presses 'A' to mark "Clean Room" as done.
4.  **Parent:** Receives message on `.../tasks/complete`. Verifies real-world work.
5.  **Parent:** Sends MQTT message to `.../tasks/approve`:
    * Payload: `{"gems": 100}`
6.  **Pet:** Gains 100 Family Gems and becomes HAPPY!

## License
MIT License.