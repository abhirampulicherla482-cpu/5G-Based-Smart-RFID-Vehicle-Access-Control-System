# 5G-Based Smart RFID Vehicle Access Control System

Real-time RFID vehicle authentication and monitoring system integrating an **Arduino Uno**, **RC522 RFID reader**, **16×2 I²C LCD**, **Raspberry Pi (Python WebSocket server)**, **5G Evolution Board** connectivity, and a live **HTML/CSS/JavaScript web dashboard**.

> **Internship Project** — *Pulicherla Abhiram* (Department of ECE, SRM University – AP)  
> Carried out at **5G Laboratory, Indian Institute of Technology Tirupati** under the guidance of **Dr. Sarvendranath Rimalapudi**.

## Project Structure

```text
5G_Smart_RFID_Vehicle_Access_Control/
├── arduino/
│   └── rfid_vehicle_access/
│       └── rfid_vehicle_access.ino   # Arduino Uno firmware (RC522 + I2C LCD + LEDs + Serial JSON)
├── dashboard/
│   ├── rfid.html                     # Real-Time Vehicle Access Dashboard (Figure 4.2)
│   ├── styles.css                    # Dark theme UI & Gate Monitor animation styles
│   └── app.js                        # WebSocket client, KPI counters, CSV export & Test Mode
├── raspberry_pi/
│   ├── server.py                     # Python Serial-to-WebSocket server + CSV + Email/SMS alerts
│   └── requirements.txt              # Python dependencies (pyserial, websockets)
├── .gitignore
└── README.md
```

## Hardware Wiring Cross-Check

### 1. RC522 RFID Reader -> Arduino Uno
| RC522 Pin | Arduino Uno Pin |
|---|---|
| `SDA (SS)` | `D10` |
| `SCK` | `D13` |
| `MOSI` | `D11` |
| `MISO` | `D12` |
| `IRQ` | `NC` (Not Connected) |
| `GND` | `GND` |
| `RST` | `D9` |
| `3.3V` | `3.3V` |

### 2. 16×2 I²C LCD Display -> Arduino Uno
| LCD Pin | Arduino Uno Pin |
|---|---|
| `SDA` | `A4` |
| `SCL` | `A5` |
| `VCC` | `5V` |
| `GND` | `GND` |

### 3. LED Connections (via 220 Ω Resistors)
| Component | Arduino Uno Pin |
|---|---|
| Green LED (+) | `D3` |
| Red LED (+) | `D4` *(matches Figure 4.1 diagram & table; note: Page 16 text table listed `D2`)* |
| LED (-) | `GND` |

> **Report Cross-Check Notes:**
> - **Red LED pin:** The text table on Page 16 lists `D2`, whereas the circuit diagrams and connection tables on Pages 17 & 23 (Figure 4.1) wire the Red LED to `D4`. The firmware defaults to `RED_LED_PIN = 4` to match the circuit diagram (change to `2` if your physical board uses `D2`).
> - **Servo & Buzzer:** Mentioned in Section 2.3 architecture text, though not wired in Figure 4.1. Optional `#define ENABLE_SERVO` and `#define ENABLE_BUZZER` hooks are included in `rfid_vehicle_access.ino`.

---

## Quick Start

### 1. Flash Arduino Uno
1. Install libraries in Arduino IDE: **MFRC522** (by GithubCommunity) and **LiquidCrystal I2C** (by Frank de Brabander).
2. Open `arduino/rfid_vehicle_access/rfid_vehicle_access.ino`.
3. Update `AUTHORIZED_UIDS[]` with your registered RFID tag UIDs.
4. Select **Arduino Uno** and upload.

### 2. Run Raspberry Pi Python Server
Connect the Arduino Uno to the Raspberry Pi via USB (with the 5G Evolution Board providing network connectivity):
```bash
cd raspberry_pi
pip3 install -r requirements.txt
python3 server.py
```
To test without an Arduino attached:
```bash
python3 server.py --simulate
```

### 3. Open the Web Dashboard
Open `dashboard/rfid.html` in a browser (Firefox / Chrome / Safari):
- Enter your Raspberry Pi WebSocket URL (e.g. `ws://10.101.0.97:8765` or `ws://localhost:8765`) and click **Connect**.
- You can also click **Simulate Granted** / **Simulate Denied** in the Gate Monitor panel to verify the UI offline.

### 4. Optional Email & SMS Alerts (on Unauthorized Scans)
Configure environment variables before launching `server.py`:
```bash
export RFID_EMAIL_ENABLED=true
export RFID_SMTP_HOST=smtp.gmail.com
export RFID_SMTP_PORT=587
export RFID_SMTP_USER="your_email@gmail.com"
export RFID_SMTP_PASS="your_app_password"
export RFID_ALERT_EMAIL_TO="security@example.com"

# SMS via 5G Evolution Board AT modem OR Twilio:
export RFID_SMS_MODE=5g_modem        # or "twilio" or "none"
export RFID_MODEM_PORT=/dev/ttyUSB2
export RFID_ALERT_PHONE_TO="+91XXXXXXXXXX"
```
