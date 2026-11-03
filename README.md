# 5G-Based Smart RFID Vehicle Access Control System

Built during my research internship at IIT Tirupati (May to July 2026).

## Overview
This system controls vehicle entry using RFID authentication. When a vehicle's RFID tag is scanned, the system checks it against authorized tags, grants or denies access, and sends the event over a 5G link to a monitoring dashboard. Unauthorized attempts trigger a security alert.

## Features
- RFID-based vehicle authentication
- Communication over a 5G Evolution Board
- Live dashboard showing authentication and access events
- Security alerts for unauthorized access attempts

## Hardware
- Arduino
- Raspberry Pi
- 5G Evolution Board
- RFID reader and tags

## Software
- Python (control logic and backend)
- Web dashboard

## How it works
1. A vehicle's RFID tag is read by the RFID reader.
2. The tag ID is passed to the Raspberry Pi.
3. The Raspberry Pi checks the ID against the authorized list.
4. The result is sent over the 5G board to the dashboard.
5. Access is granted or denied, and the event is logged and displayed.

## Demo
Video: [Demonstration video of the project](https://drive.google.com/file/d/1L19xfv1oPb1OnSActbUHB97B5ZLUgNhS/view?usp=drivesdk)

Project report: [Project Report (PDF)](5G-BASED%20SMART%20RFID%20VEHICLE%20ACCESS%20CONTROL%20SYSTEM.pdf)

## Author
Pulicherla Abhiram
B.Tech ECE, SRM University AP
