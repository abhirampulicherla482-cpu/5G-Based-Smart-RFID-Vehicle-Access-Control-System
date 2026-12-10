#!/usr/bin/env python3
"""
5G-Based Smart RFID Vehicle Access Control System
Raspberry Pi Python Backend & WebSocket Server

Features (per Report Sections 3.3, 3.4, 4.2, 4.3):
  - Reads RFID authentication events from Arduino Uno via USB Serial (9600 baud).
  - Generates server-side date & time timestamps.
  - Broadcasts live events to the HTML/CSS/JS dashboard over WebSocket (port 8765).
  - Logs all scan events to access_logs.csv.
  - Sends Email (SMTP) and SMS (5G modem AT commands or Twilio REST) alerts on DENIED access.
"""

import argparse
import asyncio
import csv
import glob
import json
import logging
import os
import smtplib
import urllib.parse
import urllib.request
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import serial
import websockets

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("rfid_server")

# -------------------- Configuration (override via environment variables) --------------------
WS_HOST = os.getenv("RFID_WS_HOST", "0.0.0.0")
WS_PORT = int(os.getenv("RFID_WS_PORT", "8765"))
SERIAL_BAUD = int(os.getenv("RFID_SERIAL_BAUD", "9600"))
LOG_CSV_PATH = Path(os.getenv("RFID_LOG_CSV", "access_logs.csv"))

# Email Alert Configuration (SMTP)
EMAIL_ALERTS_ENABLED = os.getenv("RFID_EMAIL_ENABLED", "false").lower() == "true"
SMTP_HOST = os.getenv("RFID_SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("RFID_SMTP_PORT", "587"))
SMTP_USER = os.getenv("RFID_SMTP_USER", "")
SMTP_PASS = os.getenv("RFID_SMTP_PASS", "")
ALERT_EMAIL_TO = os.getenv("RFID_ALERT_EMAIL_TO", "")

# SMS Alert Configuration: "none", "5g_modem" (AT commands over serial), or "twilio"
SMS_MODE = os.getenv("RFID_SMS_MODE", "none").lower()
ALERT_PHONE_TO = os.getenv("RFID_ALERT_PHONE_TO", "")

# 5G Evolution Board AT Modem Port (if SMS_MODE=5g_modem)
MODEM_SERIAL_PORT = os.getenv("RFID_MODEM_PORT", "/dev/ttyUSB2")
MODEM_BAUD = int(os.getenv("RFID_MODEM_BAUD", "115200"))

# Twilio Config (if SMS_MODE=twilio)
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER", "")

# -------------------- Shared State --------------------
connected_clients: Set[Any] = set()
state: Dict[str, Any] = {
    "total_scans": 0,
    "granted_count": 0,
    "denied_count": 0,
    "logs": [],  # newest first
}


def detect_arduino_port() -> Optional[str]:
    """Auto-detect common Arduino USB serial device paths on Linux/macOS."""
    env_port = os.getenv("RFID_SERIAL_PORT")
    if env_port:
        return env_port
    candidates: List[str] = []
    for pattern in ("/dev/ttyACM*", "/dev/ttyUSB*", "/dev/cu.usbmodem*", "/dev/cu.usbserial*"):
        candidates.extend(sorted(glob.glob(pattern)))
    return candidates[0] if candidates else None


def append_csv_log(date_str: str, time_str: str, uid: str, status: str) -> None:
    """Persist each vehicle access event to CSV."""
    file_exists = LOG_CSV_PATH.exists()
    with LOG_CSV_PATH.open("a", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if not file_exists:
            writer.writerow(["Date", "Time", "UID", "Status"])
        writer.writerow([date_str, time_str, uid, status])


def send_email_alert(uid: str, date_str: str, time_str: str) -> None:
    """Send an unauthorized-access email notification via SMTP."""
    if not EMAIL_ALERTS_ENABLED:
        return
    if not (SMTP_USER and SMTP_PASS and ALERT_EMAIL_TO):
        logger.warning("Email alert enabled but SMTP credentials/recipient are incomplete.")
        return

    msg = EmailMessage()
    msg["Subject"] = f"[SECURITY ALERT] Unauthorized Vehicle RFID Scan ({uid})"
    msg["From"] = SMTP_USER
    msg["To"] = ALERT_EMAIL_TO
    msg.set_content(
        "5G-Based Smart RFID Vehicle Access Control Alert\n"
        "-------------------------------------------------\n"
        f"Status : Access Denied (Unauthorized Card)\n"
        f"UID    : {uid}\n"
        f"Date   : {date_str}\n"
        f"Time   : {time_str}\n"
        "Action : Immediate security verification recommended.\n"
    )

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        logger.info("Email alert sent to %s for UID %s", ALERT_EMAIL_TO, uid)
    except Exception as exc:
        logger.error("Failed to send email alert: %s", exc)


def send_sms_alert(uid: str, date_str: str, time_str: str) -> None:
    """Send an unauthorized-access SMS via 5G Evolution Board AT commands or Twilio."""
    if SMS_MODE == "none":
        return

    body = f"SECURITY ALERT: Unauthorized RFID ({uid}) detected at {date_str} {time_str}. Access DENIED."

    if SMS_MODE == "5g_modem":
        if not ALERT_PHONE_TO:
            logger.warning("RFID_ALERT_PHONE_TO is not set for 5g_modem SMS.")
            return
        try:
            with serial.Serial(MODEM_SERIAL_PORT, MODEM_BAUD, timeout=3) as modem:
                modem.write(b"AT+CMGF=1\r")
                modem.write(f'AT+CMGS="{ALERT_PHONE_TO}"\r'.encode("ascii"))
                modem.write(body.encode("ascii", errors="ignore") + b"\x1A")
            logger.info("SMS sent via 5G modem to %s", ALERT_PHONE_TO)
        except Exception as exc:
            logger.error("Failed to send SMS via 5G modem: %s", exc)

    elif SMS_MODE == "twilio":
        if not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_FROM_NUMBER and ALERT_PHONE_TO):
            logger.warning("Twilio SMS selected but credentials/phone numbers are incomplete.")
            return
        url = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}/Messages.json"
        data = urllib.parse.urlencode(
            {"To": ALERT_PHONE_TO, "From": TWILIO_FROM_NUMBER, "Body": body}
        ).encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        import base64

        creds = base64.b64encode(f"{TWILIO_ACCOUNT_SID}:{TWILIO_AUTH_TOKEN}".encode("utf-8")).decode("ascii")
        req.add_header("Authorization", f"Basic {creds}")
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                logger.info("Twilio SMS sent (HTTP %s)", resp.status)
        except Exception as exc:
            logger.error("Failed to send Twilio SMS: %s", exc)


async def broadcast_json(payload: Dict[str, Any]) -> None:
    """Broadcast a JSON message to all connected WebSocket dashboard clients."""
    if not connected_clients:
        return
    message = json.dumps(payload)
    await asyncio.gather(
        *(client.send(message) for client in list(connected_clients)),
        return_exceptions=True,
    )


async def process_scan(uid: str, status: str) -> None:
    """Update counts, log to CSV, broadcast to dashboard, and trigger alerts if denied."""
    normalized_status = "GRANTED" if status.upper() == "GRANTED" else "DENIED"
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%I:%M:%S %p").lower()

    state["total_scans"] += 1
    if normalized_status == "GRANTED":
        state["granted_count"] += 1
    else:
        state["denied_count"] += 1

    entry = {
        "type": "scan",
        "uid": uid,
        "status": normalized_status,
        "date": date_str,
        "time": time_str,
        "total_scans": state["total_scans"],
        "granted_count": state["granted_count"],
        "denied_count": state["denied_count"],
    }

    state["logs"].insert(0, {"date": date_str, "time": time_str, "uid": uid, "status": normalized_status})
    state["logs"] = state["logs"][:100]

    append_csv_log(date_str, time_str, uid, normalized_status)
    logger.info("RFID Scan -> UID=%s | Status=%s | Time=%s", uid, normalized_status, time_str)

    await broadcast_json(entry)

    if normalized_status == "DENIED":
        loop = asyncio.get_running_loop()
        loop.run_in_executor(None, send_email_alert, uid, date_str, time_str)
        loop.run_in_executor(None, send_sms_alert, uid, date_str, time_str)


def parse_arduino_line(raw_line: str) -> Optional[Dict[str, str]]:
    """Parse JSON or fallback text lines emitted by Arduino Uno."""
    line = raw_line.strip()
    if not line:
        return None
    try:
        parsed = json.loads(line)
        if "uid" in parsed and "status" in parsed:
            return {"uid": str(parsed["uid"]), "status": str(parsed["status"])}
        if parsed.get("event") == "SYSTEM_READY":
            logger.info("Arduino reported: %s", parsed.get("message", "Ready"))
        return None
    except json.JSONDecodeError:
        return None


async def serial_reader_task(serial_port: str) -> None:
    """Continuously read RFID scan events from the Arduino Uno USB serial port."""
    while True:
        try:
            logger.info("Opening serial connection to Arduino on %s (%d baud)...", serial_port, SERIAL_BAUD)
            with serial.Serial(serial_port, SERIAL_BAUD, timeout=0.5) as ser:
                while True:
                    raw_bytes = await asyncio.to_thread(ser.readline)
                    if not raw_bytes:
                        continue
                    line = raw_bytes.decode("utf-8", errors="replace")
                    parsed = parse_arduino_line(line)
                    if parsed:
                        await process_scan(parsed["uid"], parsed["status"])
        except serial.SerialException as exc:
            logger.error("Serial error on %s: %s. Retrying in 3s...", serial_port, exc)
            await asyncio.sleep(3)
        except Exception as exc:
            logger.error("Unexpected serial reader error: %s. Retrying in 3s...", exc)
            await asyncio.sleep(3)


async def simulation_task() -> None:
    """Emit periodic test RFID scans when running with --simulate (no Arduino needed)."""
    demo_events = [("f4 31 3 7", "GRANTED"), ("97 94 d5 6", "DENIED")]
    idx = 0
    logger.info("Running in --simulate mode (emitting sample scans every 6 seconds).")
    while True:
        await asyncio.sleep(6)
        uid, status = demo_events[idx % len(demo_events)]
        idx += 1
        await process_scan(uid, status)


async def ws_handler(websocket: Any) -> None:
    """Handle dashboard WebSocket client connections and commands."""
    connected_clients.add(websocket)
    logger.info("Dashboard client connected (%d active).", len(connected_clients))
    try:
        await websocket.send(
            json.dumps(
                {
                    "type": "init",
                    "total_scans": state["total_scans"],
                    "granted_count": state["granted_count"],
                    "denied_count": state["denied_count"],
                    "logs": state["logs"],
                }
            )
        )
        async for message in websocket:
            try:
                cmd = json.loads(message)
            except json.JSONDecodeError:
                continue
            if cmd.get("action") == "clear":
                state["total_scans"] = 0
                state["granted_count"] = 0
                state["denied_count"] = 0
                state["logs"] = []
                await broadcast_json({"type": "clear"})
    finally:
        connected_clients.discard(websocket)
        logger.info("Dashboard client disconnected (%d active).", len(connected_clients))


async def main() -> None:
    parser = argparse.ArgumentParser(description="5G RFID Vehicle Access Control Server")
    parser.add_argument("--port", help="Arduino serial port (e.g. /dev/ttyACM0)", default=None)
    parser.add_argument("--simulate", action="store_true", help="Simulate RFID scans without Arduino hardware")
    args = parser.parse_args()

    serial_port = args.port or detect_arduino_port()

    async with websockets.serve(ws_handler, WS_HOST, WS_PORT):
        logger.info("WebSocket server listening on ws://%s:%d", WS_HOST, WS_PORT)
        if args.simulate or not serial_port:
            if not args.simulate and not serial_port:
                logger.warning("No Arduino serial port detected. Falling back to --simulate mode.")
            await simulation_task()
        else:
            await serial_reader_task(serial_port)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped.")
