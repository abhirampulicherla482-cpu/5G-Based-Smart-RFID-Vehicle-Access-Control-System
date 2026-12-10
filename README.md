# 5G-Based Smart RFID Vehicle Access Control System

**An Intelligent Vehicle Authentication and Real-Time Monitoring System Using RFID, Arduino, Raspberry Pi and 5G Communication**

---

## 1. Project Overview

The 5G-Based Smart RFID Vehicle Access Control System is an intelligent security solution designed to automate vehicle authentication, monitor access activities in real time, and generate alerts for unauthorized access attempts.

The project integrates RFID technology, embedded systems, Raspberry Pi computing, Python programming, web technologies, and 5G communication to develop a smart vehicle access control prototype.

The system uses an Arduino Uno interfaced with an RC522 RFID reader to authenticate registered RFID cards. The authentication information is transmitted to a Raspberry Pi, where a Python-based backend server processes the received data, maintains access records, and updates a real-time web dashboard.

A 5G Evolution Board provides network connectivity for remote monitoring and data transmission. Whenever an unauthorized RFID card is detected, the system generates SMS and email notifications to alert security personnel.

**Key Features**

- RFID-based vehicle authentication.
- Arduino-based embedded hardware control.
- Raspberry Pi-based backend processing.
- Python-based server development.
- 5G-enabled network connectivity.
- Real-time web dashboard monitoring.
- WebSocket-based live data updates.
- Automatic vehicle access logging.
- Timestamp-based event tracking.
- SMS and email security notifications.

---

# 2. Overall System Architecture

The proposed system consists of four major architectural layers:

1. Data Acquisition Layer
2. Embedded Processing and Authentication Layer
3. Backend Processing and 5G Communication Layer
4. Monitoring and Security Alert Layer

## 2.1 Complete System Architecture Block Diagram

```mermaid
flowchart TB

    subgraph L1["LAYER 1: DATA ACQUISITION"]
        A["Vehicle / User"]
        B["RFID Card / Tag"]
        C["RC522 RFID Reader"]
        A --> B
        B --> C
    end

    subgraph L2["LAYER 2: EMBEDDED PROCESSING AND AUTHENTICATION"]
        D["Arduino Uno Controller"]
        E["RFID UID Extraction"]
        F{"UID Authentication"}
        G["Authorized Access"]
        H["Unauthorized Access"]
        I["16x2 LCD Display"]
        J["Green LED Indicator"]
        K["Red LED Indicator"]

        C -->|"SPI Communication"| D
        D --> E
        E --> F
        F -->|"Valid UID"| G
        F -->|"Invalid UID"| H
        G --> I
        H --> I
        G --> J
        H --> K
    end

    subgraph L3["LAYER 3: BACKEND PROCESSING AND 5G COMMUNICATION"]
        L["Raspberry Pi"]
        M["USB Serial Data Reception"]
        N["Python Backend Server"]
        O["RFID Data Processing"]
        P["UID and Access Status"]
        Q["Timestamp Generation"]
        R["Vehicle Access Log Management"]
        S["5G Evolution Board"]
        T["5G Network Connectivity"]

        D -->|"USB Serial Communication"| L
        L --> M
        M --> N
        N --> O
        O --> P
        P --> Q
        Q --> R
        L --> S
        S --> T
    end

    subgraph L4["LAYER 4: MONITORING AND SECURITY ALERTS"]
        U["WebSocket Communication"]
        V["Real-Time Web Dashboard"]
        W["Total RFID Scans"]
        X["Authorized Access Records"]
        Y["Unauthorized Access Records"]
        Z["Vehicle Activity and Timestamps"]
        AA{"Unauthorized Access Event?"}
        AB["SMS Notification"]
        AC["Email Notification"]
        AD["Security Personnel"]

        N --> U
        T -->|"Network Connectivity"| U
        U --> V
        V --> W
        V --> X
        V --> Y
        V --> Z

        P --> AA
        AA -->|"Yes"| AB
        AA -->|"Yes"| AC
        AB --> AD
        AC --> AD
    end

    style L1 fill:#eaf2f8,stroke:#2874a6,stroke-width:1px,color:#17202a
    style L2 fill:#e8f8f5,stroke:#148f77,stroke-width:1px,color:#17202a
    style L3 fill:#f4ecf7,stroke:#7d3c98,stroke-width:1px,color:#17202a
    style L4 fill:#fef5e7,stroke:#ca6f1e,stroke-width:1px,color:#17202a
```

## 2.2 Architecture Description

### Layer 1: Data Acquisition

- RC522 RFID reader detects RFID cards and tags.
- Reads the unique identification number (UID).
- Transfers the UID to Arduino Uno through SPI communication.

### Layer 2: Embedded Processing and Authentication

- Arduino Uno acts as the main hardware controller.
- Compares scanned RFID UIDs with registered authorized IDs.
- Determines whether access should be granted or denied.
- Controls the LCD display and LED indicators.
- Transmits authentication information to Raspberry Pi.

### Layer 3: Backend Processing and 5G Communication

- Raspberry Pi receives authentication data through USB serial communication.
- Python backend server processes incoming information.
- Generates timestamps and maintains vehicle access records.
- 5G Evolution Board provides network connectivity.
- WebSocket communication enables real-time dashboard updates.

### Layer 4: Monitoring and Security Alerts

- Web dashboard displays live authentication information.
- Maintains authorized and unauthorized access logs.
- Displays vehicle access status and timestamps.
- Generates SMS and email notifications for unauthorized access attempts.

---

# 3. System Workflow

## 3.1 RFID Authentication Workflow

The following flowchart represents the authentication process performed by Arduino Uno.

```mermaid
flowchart TD
    A(["START"]) --> B["Initialize Arduino Uno"]
    B --> C["Initialize RC522 RFID Reader"]
    C --> D["Initialize LCD and LEDs"]
    D --> E["Display: Scan Your Card"]

    E --> F["Detect RFID Card"]
    F --> G["Read Unique Identification Number"]
    G --> H{"Is UID Authorized?"}

    H -->|"YES"| I["Access Granted"]
    H -->|"NO"| J["Access Denied"]

    I --> K["Green LED ON"]
    I --> L["LCD: Access Granted"]

    J --> M["Red LED ON"]
    J --> N["LCD: Access Denied"]

    K --> O["Transmit Authentication Data"]
    L --> O
    M --> O
    N --> O

    O --> P["Send Data to Raspberry Pi"]
    P --> Q["Continue Monitoring"]
    Q --> E
```

## 3.2 Raspberry Pi Backend Workflow

The Raspberry Pi serves as the backend processing and communication unit.

```mermaid
flowchart TD
    A["Arduino Uno"] -->|"USB Serial Communication"| B["Raspberry Pi"]

    B --> C["Python Backend Server"]
    C --> D["Receive RFID Data"]
    D --> E["Extract UID and Access Status"]
    E --> F["Generate Timestamp"]
    F --> G["Create Vehicle Access Record"]

    G --> H["Update Dashboard Data"]
    H --> I["WebSocket Communication"]
    I --> J["Real-Time Web Dashboard"]

    E --> K{"Unauthorized Access?"}

    K -->|"YES"| L["Generate Security Alert"]
    K -->|"NO"| M["Normal Monitoring"]

    L --> N["SMS Notification"]
    L --> O["Email Notification"]

    N --> P["Security Personnel"]
    O --> P
```

## 3.3 5G Communication Workflow

```mermaid
flowchart TD
    A["Arduino Uno"] --> B["Raspberry Pi"]
    B --> C["Python Backend Server"]

    C --> D["Process Authentication Information"]
    D --> E["5G Evolution Board"]
    E --> F["5G Network Connectivity"]

    D --> G["WebSocket Server"]
    F --> H["Network Communication"]
    H --> I["Remote Dashboard Access"]
    G --> I

    I --> J["Real-Time Vehicle Monitoring"]
    I --> K["Access Logs and Timestamps"]
```

---

# 4. Hardware Requirements

| S.No. | Component | Function |
|---|---|---|
| 1 | Arduino Uno | Main controller and authentication |
| 2 | RC522 RFID Reader | Reads RFID card UID |
| 3 | RFID Cards / Tags | User identification |
| 4 | Raspberry Pi | Backend processing and communication |
| 5 | 5G Evolution Board | Network connectivity |
| 6 | 16×2 I²C LCD | Displays authentication status |
| 7 | Green LED | Authorized access indication |
| 8 | Red LED | Unauthorized access indication |
| 9 | 220Ω Resistors | LED current limiting |
| 10 | Breadboard | Prototype circuit assembly |
| 11 | Jumper Wires | Hardware connections |

---

# 5. Software Requirements and Technologies

| Technology | Application |
|---|---|
| Arduino IDE | Embedded programming |
| C/C++ | Arduino firmware development |
| Python | Backend server development |
| HTML | Web dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Dashboard functionality |
| WebSocket | Real-time communication |
| SPI | RFID reader communication |
| USB Serial | Arduino–Raspberry Pi communication |
| 5G Communication | Network connectivity |

---

# 6. Circuit Connections

## 6.1 RC522 RFID Reader to Arduino Uno

| RC522 Pin | Arduino Uno Pin |
|---|---|
| SDA / SS | D10 |
| SCK | D13 |
| MOSI | D11 |
| MISO | D12 |
| RST | D9 |
| 3.3V | 3.3V |
| GND | GND |

Communication Protocol: SPI

## 6.2 16×2 I²C LCD to Arduino Uno

| LCD Pin | Arduino Uno Pin |
|---|---|
| SDA | A4 |
| SCL | A5 |
| VCC | 5V |
| GND | GND |

Communication Protocol: I²C

## 6.3 LED Connections

| Component | Arduino Uno Pin |
|---|---|
| Green LED | D3 |
| Red LED | D2 |

Both LEDs use 220Ω current-limiting resistors.

## 6.4 Arduino Uno to Raspberry Pi

| Device | Connection |
|---|---|
| Arduino Uno | USB Serial Connection |
| Raspberry Pi | USB Port |

The Arduino Uno transmits RFID authentication information to Raspberry Pi through USB serial communication.

---

# 7. Implementation Details

## 7.1 Arduino Firmware

The Arduino Uno program is responsible for:

- Initializing the RC522 RFID reader.
- Initializing the LCD display.
- Configuring LED output pins.
- Establishing serial communication.
- Reading RFID card UIDs.
- Comparing UIDs against authorized IDs.
- Determining authentication status.
- Controlling the LCD and LED indicators.
- Transmitting authentication data to Raspberry Pi.

## 7.2 Raspberry Pi Backend

The Raspberry Pi executes the Python-based backend server.

The backend performs the following operations:

1. Establishes serial communication with Arduino Uno.
2. Receives RFID authentication information.
3. Extracts UID and access status.
4. Generates the current timestamp.
5. Creates structured access records.
6. Updates dashboard information.
7. Communicates with dashboard clients using WebSocket.
8. Generates SMS and email notifications for unauthorized access attempts.

## 7.3 Web Dashboard

The web dashboard is developed using HTML, CSS, JavaScript, and WebSocket communication.

Dashboard information includes:

- Total RFID scans.
- Authorized access count.
- Unauthorized access count.
- Latest vehicle activity.
- RFID authentication status.
- Date and time.
- Recent vehicle access logs.

The dashboard updates automatically whenever a new RFID authentication event is received.

## 7.4 5G Communication

The Raspberry Pi communicates through the 5G Evolution Board to provide network connectivity.

The 5G communication infrastructure supports:

- Real-time dashboard updates.
- Remote vehicle access monitoring.
- Transmission of authentication information.
- Delivery of security notifications.

---

# 8. Repository Structure

The following is a recommended GitHub repository organization.

```text
5G-Smart-RFID-Vehicle-Access-Control/
│
├── README.md
│
├── Arduino/
│   └── rfid_access_control.ino
│
├── RaspberryPi/
│   ├── server.py
│   └── requirements.txt
│
├── Dashboard/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── Documentation/
│   ├── system_architecture.png
│   ├── circuit_diagram.png
│   └── project_report.pdf
│
├── Screenshots/
│   ├── hardware_setup.jpg
│   ├── dashboard.png
│   ├── authorized_access.png
│   └── unauthorized_access.png
│
└── LICENSE
```

Note: This is a suggested organization. Update the filenames to match the actual files in your repository.

---

# 9. Installation and Setup

## 9.1 Hardware Setup

1. Connect the RC522 RFID reader to Arduino Uno according to the circuit connections.
2. Connect the 16×2 I²C LCD display.
3. Connect the green and red LED indicators with appropriate resistors.
4. Connect Arduino Uno to Raspberry Pi using USB.
5. Connect the 5G Evolution Board to Raspberry Pi according to its interface requirements.
6. Verify the hardware connections before powering the system.

## 9.2 Arduino Setup

1. Install Arduino IDE.
2. Connect Arduino Uno to your computer.
3. Open the Arduino firmware file.
4. Install the required RFID and LCD libraries.
5. Select the correct Arduino board and port.
6. Upload the firmware.

## 9.3 Raspberry Pi Setup

1. Set up the Raspberry Pi operating system.
2. Install Python and the required project dependencies.
3. Connect Arduino Uno through USB.
4. Configure the correct serial communication port.
5. Configure the Python backend.
6. Establish network connectivity using the 5G Evolution Board.

## 9.4 Dashboard Setup

1. Configure the dashboard files.
2. Set up the backend communication endpoint.
3. Configure the WebSocket connection.
4. Open the dashboard through a supported web browser.
5. Verify that RFID events are displayed correctly.

Note: Exact installation commands and configuration values should be added after confirming the actual source files and dependencies.

---

# 10. Running the Project

The overall execution sequence is:

1. Power ON the Arduino Uno.
2. Initialize the RFID reader, LCD, and LED indicators.
3. Start the Python backend server on Raspberry Pi.
4. Establish USB serial communication.
5. Initialize the WebSocket server.
6. Establish 5G network connectivity.
7. Open the real-time web dashboard.
8. Scan an authorized or unauthorized RFID card.
9. Observe the local authentication result.
10. Verify the dashboard update and corresponding access record.
11. Verify SMS and email notifications for unauthorized access.

---

# 11. Testing and Experimental Results

The prototype was evaluated using authorized and unauthorized RFID cards.

## 11.1 Authorized RFID Card

| Parameter | Observed Result |
|---|---|
| RFID Authentication | Successful |
| LCD Display | Access Granted |
| Green LED | ON |
| Dashboard Update | Successful |
| Access Log | Recorded |
| SMS Notification | Not Generated |
| Email Notification | Not Generated |

## 11.2 Unauthorized RFID Card

| Parameter | Observed Result |
|---|---|
| RFID Authentication | Failed |
| LCD Display | Access Denied |
| Red LED | ON |
| Dashboard Update | Successful |
| Access Log | Recorded |
| SMS Notification | Generated |
| Email Notification | Delivered |

## 11.3 Experimental Outcome

The experimental results demonstrate:

- Successful RFID authentication.
- Correct authorized and unauthorized access identification.
- Proper LCD and LED operation.
- Serial communication between Arduino Uno and Raspberry Pi.
- Real-time dashboard updates.
- Successful vehicle access logging.
- SMS and email notifications for unauthorized access attempts.

---

# 12. Screenshots and Project Demonstration

Add actual photographs and screenshots from your project in this section.

## 12.1 Hardware Implementation

Place your complete hardware setup photograph here.

```markdown
![Hardware Setup](Screenshots/hardware_setup.jpg)
```

## 12.2 Real-Time Web Dashboard

Place your dashboard screenshot here.

```markdown
![Web Dashboard](Screenshots/dashboard.png)
```

## 12.3 Authorized Access

```markdown
![Authorized Access](Screenshots/authorized_access.png)
```

## 12.4 Unauthorized Access

```markdown
![Unauthorized Access](Screenshots/unauthorized_access.png)
```

Replace these image paths with the actual filenames uploaded to your repository.

---

# 13. Advantages

- Fast and contactless RFID authentication.
- Improved vehicle access security.
- Reduced manual verification.
- Real-time vehicle activity monitoring.
- Automatic unauthorized access notifications.
- Centralized digital access records.
- Integration of embedded systems and 5G communication.
- Cost-effective prototype implementation.
- Expandable architecture for larger deployments.

---

# 14. Limitations

- The current implementation is a prototype developed for demonstration purposes.
- RFID authentication depends on the operating range of the RC522 reader.
- Continuous operation requires stable communication between Arduino and Raspberry Pi.
- Dashboard accessibility depends on network connectivity.
- Lost or cloned RFID cards require additional security mechanisms.
- The current implementation uses registered RFID UIDs for authentication.

---

# 15. Future Scope

The system can be enhanced through the following developments:

- Automatic boom barrier integration.
- Automatic Number Plate Recognition (ANPR).
- Facial recognition-based authentication.
- Android and iOS mobile applications.
- Cloud database integration using Firebase, AWS, or Microsoft Azure.
- AI-based vehicle identification and anomaly detection.
- GPS-based vehicle tracking.
- Multi-gate access management.
- Advanced RFID security and encryption mechanisms.

---

# 16. Applications

- Educational institutions and university campuses.
- Industrial facilities and factories.
- Corporate offices and business parks.
- Residential communities and gated apartments.
- Smart parking management systems.
- Government buildings and research organizations.
- Airports and logistics centers.
- Smart city infrastructure.

---

# 17. Conclusion

The 5G-Based Smart RFID Vehicle Access Control System was successfully designed, implemented, and evaluated for secure vehicle authentication and real-time monitoring.

The system utilizes Arduino Uno and RC522 RFID technology to authenticate RFID cards, while the LCD display and LED indicators provide immediate local feedback.

Authentication information is transmitted to Raspberry Pi, where a Python-based backend server processes the received data and updates the real-time dashboard through WebSocket communication.

The integration of the 5G Evolution Board provides network connectivity for remote monitoring and rapid transmission of vehicle access information. The system also generates SMS and email notifications whenever unauthorized access attempts are detected.

Experimental results demonstrate reliable RFID authentication, effective hardware-software communication, real-time dashboard operation, and successful security notification generation.

The project demonstrates the practical integration of embedded systems, RFID technology, Raspberry Pi computing, Python programming, web technologies, and 5G communication for intelligent vehicle access management.

---

# 18. Project Information

| Detail | Information |
|---|---|
| Project Title | 5G-Based Smart RFID Vehicle Access Control System |
| Internship Organization | Indian Institute of Technology Tirupati (IIT Tirupati) |
| Laboratory | 5G Laboratory |
| Institution | SRM University – AP |
| Domain | Embedded Systems, RFID, IoT and 5G Communication |
| Project Author | Pulicherla Abhiram |
| Project Guide | Dr. Sarvendranath Rimalapudi |

---

# 19. License

This project was developed for academic and educational purposes.

An appropriate open-source license can be added before permitting reuse or redistribution.

---

**Project Domain:** Embedded Systems | RFID | Raspberry Pi | Python | IoT | 5G Communication | Web Development
