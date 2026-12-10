/*
 * 5G-Based Smart RFID Vehicle Access Control System
 * Controller: Arduino Uno (ATmega328P)
 *
 * Hardware Connections (Cross-checked with Report Chapter 3 & Figure 4.1):
 * -----------------------------------------------------------------------
 * RC522 RFID Reader (SPI - 3.3V):
 *   - SDA (SS)  -> D10
 *   - SCK       -> D13
 *   - MOSI      -> D11
 *   - MISO      -> D12
 *   - IRQ       -> Not Connected (NC)
 *   - GND       -> GND
 *   - RST       -> D9
 *   - 3.3V      -> 3.3V
 *
 * 16x2 I2C LCD Display (5V):
 *   - SDA       -> A4
 *   - SCL       -> A5
 *   - VCC       -> 5V
 *   - GND       -> GND
 *
 * Status LEDs (via 220 Ohm current-limiting resistors):
 *   - Green LED (+) -> D3
 *   - Red LED (+)   -> D4  (Matches Figure 4.1 diagram & table; note: Page 16 text lists D2)
 *   - LED (-)       -> GND
 *
 * Serial Communication:
 *   - USB Serial (9600 baud) -> Raspberry Pi
 */

#include <SPI.h>
#include <MFRC522.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// -------------------- Pin Definitions --------------------
#define SS_PIN         10
#define RST_PIN         9
#define GREEN_LED_PIN   3
#define RED_LED_PIN     4   // Change to 2 if wired to D2 per Chapter 3.1 text table

// Optional actuators mentioned in Architecture Section 2.3 (set to 1 if connected)
#define ENABLE_SERVO    0
#define ENABLE_BUZZER   0
#if ENABLE_SERVO
  #include <Servo.h>
  #define SERVO_PIN     6
  Servo gateServo;
#endif
#if ENABLE_BUZZER
  #define BUZZER_PIN    5
#endif

// -------------------- LCD & RFID Setup --------------------
// Common I2C addresses are 0x27 or 0x3F. Change to 0x3F if your LCD stays blank.
LiquidCrystal_I2C lcd(0x27, 16, 2);
MFRC522 rfid(SS_PIN, RST_PIN);

// -------------------- Authorized RFID UIDs --------------------
// Format matches RC522 lowercase hex bytes separated by single spaces (as shown in dashboard logs)
// Update this list with your registered vehicle RFID card UIDs.
const char* AUTHORIZED_UIDS[] = {
  "f4 31 3 7",
  "f4 31 03 07",
  "a1 b2 c3 d4"
};
const int NUM_AUTHORIZED_UIDS = sizeof(AUTHORIZED_UIDS) / sizeof(AUTHORIZED_UIDS[0]);

// Timing constants (milliseconds)
const unsigned long RESULT_DISPLAY_MS = 3000;
const unsigned long SCAN_DEBOUNCE_MS  = 1500;
unsigned long lastScanTime = 0;

void showIdleScreen() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("5G Smart RFID");
  lcd.setCursor(0, 1);
  lcd.print("Scan Your Card");
  digitalWrite(GREEN_LED_PIN, LOW);
  digitalWrite(RED_LED_PIN, LOW);
}

String readFormattedUID() {
  String uidStr = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    uidStr += String(rfid.uid.uidByte[i], HEX);
    if (i < rfid.uid.size - 1) {
      uidStr += " ";
    }
  }
  uidStr.toLowerCase();
  return uidStr;
}

String readPaddedUID() {
  String uidStr = "";
  for (byte i = 0; i < rfid.uid.size; i++) {
    if (rfid.uid.uidByte[i] < 0x10) {
      uidStr += "0";
    }
    uidStr += String(rfid.uid.uidByte[i], HEX);
    if (i < rfid.uid.size - 1) {
      uidStr += " ";
    }
  }
  uidStr.toLowerCase();
  return uidStr;
}

bool isAuthorized(const String& uidCompact, const String& uidPadded) {
  for (int i = 0; i < NUM_AUTHORIZED_UIDS; i++) {
    String registered = String(AUTHORIZED_UIDS[i]);
    registered.toLowerCase();
    if (uidCompact == registered || uidPadded == registered) {
      return true;
    }
  }
  return false;
}

void sendSerialEvent(const String& uid, bool granted) {
  // Structured JSON line for Raspberry Pi Python server
  Serial.print("{\"uid\":\"");
  Serial.print(uid);
  Serial.print("\",\"status\":\"");
  Serial.print(granted ? "GRANTED" : "DENIED");
  Serial.println("\"}");
}

void setup() {
  Serial.begin(9600);
  while (!Serial) {
    ; // Wait for serial port when needed
  }

  pinMode(GREEN_LED_PIN, OUTPUT);
  pinMode(RED_LED_PIN, OUTPUT);
  digitalWrite(GREEN_LED_PIN, LOW);
  digitalWrite(RED_LED_PIN, LOW);

#if ENABLE_BUZZER
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
#endif

#if ENABLE_SERVO
  gateServo.attach(SERVO_PIN);
  gateServo.write(0); // Gate closed
#endif

  SPI.begin();
  rfid.PCD_Init();

  lcd.init();
  lcd.backlight();
  showIdleScreen();

  Serial.println("{\"event\":\"SYSTEM_READY\",\"message\":\"Arduino RFID Controller Initialized\"}");
}

void loop() {
  // Look for a new RFID card
  if (!rfid.PICC_IsNewCardPresent()) {
    return;
  }
  if (!rfid.PICC_ReadCardSerial()) {
    return;
  }

  // Prevent duplicate rapid reads of the same card
  if (millis() - lastScanTime < SCAN_DEBOUNCE_MS) {
    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
    return;
  }
  lastScanTime = millis();

  String uidCompact = readFormattedUID();
  String uidPadded  = readPaddedUID();
  bool granted = isAuthorized(uidCompact, uidPadded);

  lcd.clear();
  if (granted) {
    digitalWrite(GREEN_LED_PIN, HIGH);
    digitalWrite(RED_LED_PIN, LOW);

    lcd.setCursor(0, 0);
    lcd.print("Access Granted");
    lcd.setCursor(0, 1);
    lcd.print(uidCompact.substring(0, 16));

#if ENABLE_SERVO
    gateServo.write(90); // Open barrier
#endif
#if ENABLE_BUZZER
    tone(BUZZER_PIN, 1800, 150);
#endif
  } else {
    digitalWrite(GREEN_LED_PIN, LOW);
    digitalWrite(RED_LED_PIN, HIGH);

    lcd.setCursor(0, 0);
    lcd.print("Access Denied");
    lcd.setCursor(0, 1);
    lcd.print(uidCompact.substring(0, 16));

#if ENABLE_BUZZER
    tone(BUZZER_PIN, 600, 500);
#endif
  }

  // Transmit UID and access status to Raspberry Pi over USB Serial
  sendSerialEvent(uidCompact, granted);

  // Halt PICC and stop encryption
  rfid.PICC_HaltA();
  rfid.PCD_StopCrypto1();

  delay(RESULT_DISPLAY_MS);

#if ENABLE_SERVO
  if (granted) {
    gateServo.write(0); // Close barrier after delay
  }
#endif

  showIdleScreen();
}
