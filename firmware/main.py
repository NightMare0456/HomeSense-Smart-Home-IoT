
import network
import time
import dht
import urequests
from machine import Pin

# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

WIFI_SSID = "Wokwi-GUEST"
WIFI_PASSWORD = ""

THINGSPEAK_API_KEY = "Your THINGSPEAK_API_KEY"

# Temperature thresholds
FAN_ON_TEMP = 30
FAN_OFF_TEMP = 28
CRITICAL_TEMP = 35

# Motor speed settings (microseconds)
NORMAL_SPEED = 2000
HIGH_SPEED = 1000

# Motor running time
MOTOR_RUN_TIME = 2000

# Cloud upload interval
UPLOAD_INTERVAL = 20000


# ==================================================
# 2. HARDWARE INITIALIZATION
# ==================================================

# DHT22 sensor
sensor = dht.DHT22(Pin(15))

# Fan indicator LED (lower LED only)
fan_led = Pin(4, Pin.OUT)

# A4988 Stepper Driver
step_pin = Pin(18, Pin.OUT)
dir_pin = Pin(19, Pin.OUT)

# Motor direction
MOTOR_DIRECTION = 0

# Initial hardware states
fan_led.value(0)
step_pin.value(0)
dir_pin.value(MOTOR_DIRECTION)


# ==================================================
# 3. SYSTEM VARIABLES
# ==================================================

fan_status = False
alert_code = 0
motor_speed = 0

last_upload = time.ticks_ms() - UPLOAD_INTERVAL


# ==================================================
# 4. WIFI CONNECTION
# ==================================================

wifi = network.WLAN(network.STA_IF)
wifi.active(True)


def connect_wifi():

    if wifi.isconnected():
        return True

    print("Connecting to WiFi...")

    try:
        wifi.connect(WIFI_SSID, WIFI_PASSWORD)

        for attempt in range(20):

            if wifi.isconnected():

                print("WiFi Connected!")
                print("IP Address:", wifi.ifconfig()[0])

                return True

            print("Connecting...", attempt + 1)
            time.sleep(1)

    except Exception as error:

        print("WiFi Error:", error)

    print("WiFi Connection Failed!")
    return False


# ==================================================
# 5. ENVIRONMENT CLASSIFICATION
# ==================================================

def check_environment(temp, humidity):

    if temp >= CRITICAL_TEMP:

        return 2, "CRITICAL"

    elif temp >= FAN_ON_TEMP or humidity >= 70 or humidity <= 30:

        return 1, "WARNING"

    else:

        return 0, "NORMAL"


# ==================================================
# 6. AUTOMATIC FAN TEMPERATURE CONTROL
# ==================================================

def control_fan(temp):

    global fan_status
    global motor_speed

    if temp >= FAN_ON_TEMP:

        fan_status = True

    elif temp <= FAN_OFF_TEMP:

        fan_status = False

    if not fan_status:

        motor_speed = 0
        fan_led.value(0)

        print("FAN STATUS: OFF")

    elif temp >= CRITICAL_TEMP:

        motor_speed = HIGH_SPEED
        fan_led.value(1)

        print("FAN STATUS: ON - HIGH SPEED")

    else:

        motor_speed = NORMAL_SPEED
        fan_led.value(1)

        print("FAN STATUS: ON - NORMAL SPEED")


# ==================================================
# 7. A4988 STEPPER MOTOR CONTROL
# ==================================================

def stop_motor():

    step_pin.value(0)

    print("STEPPER MOTOR STOPPED")


def run_stepper(duration_ms, speed_delay):

    if not fan_status:

        stop_motor()
        return

    dir_pin.value(MOTOR_DIRECTION)

    print("STEPPER MOTOR ROTATING")

    start_time = time.ticks_ms()

    while time.ticks_diff(
        time.ticks_ms(), start_time
    ) < duration_ms:

        step_pin.value(1)
        time.sleep_us(5)

        step_pin.value(0)
        time.sleep_us(speed_delay)

    step_pin.value(0)


# ==================================================
# 8. THINGSPEAK CLOUD UPLOAD
# ==================================================

def upload_data(temp, humidity, code, fan, speed):

    if not connect_wifi():

        print("Cloud upload skipped: WiFi unavailable")
        return

    url = (
        "https://api.thingspeak.com/update?"
        "api_key=" + THINGSPEAK_API_KEY +
        "&field1=" + str(temp) +
        "&field2=" + str(humidity) +
        "&field3=" + str(code) +
        "&field4=" + str(1 if fan else 0) +
        "&field5=" + str(speed)
    )

    response = None

    try:

        print("Uploading to ThingSpeak...")

        response = urequests.get(url)

        result = response.text.strip()

        if result.isdigit() and int(result) > 0:

            print("Upload Successful!")
            print("Entry ID:", result)

        else:

            print("Upload Failed!")
            print("Server Response:", result)

    except Exception as error:

        print("Upload Error:", error)

    finally:

        if response is not None:
            response.close()


# ==================================================
# 9. SYSTEM STARTUP
# ==================================================

print("\n")
print("======================================")
print("       HOMESENSE SMART MONITOR")
print("======================================")
print("ESP32 + DHT22 + A4988")
print("Automatic Temperature-Based Motor")
print("ThingSpeak Cloud Monitoring")
print("Upper Alert LED: DISABLED")
print("======================================")

stop_motor()

connect_wifi()


# ==================================================
# 10. MAIN MONITORING LOOP
# ==================================================

while True:

    try:

        # Read temperature and humidity
        sensor.measure()

        temperature = sensor.temperature()
        humidity = sensor.humidity()

        # Environment classification
        alert_code, status = check_environment(
            temperature,
            humidity
        )

        # Automatic fan control
        control_fan(temperature)

        # Display monitoring results
        print("\n")
        print("======================================")
        print("       HOMESENSE LIVE MONITORING")
        print("======================================")

        print("Temperature:", temperature, "C")
        print("Humidity:", humidity, "%")
        print("Environment:", status)
        print("Alert Code:", alert_code)

        print(
            "Fan Status:",
            "ON" if fan_status else "OFF"
        )

        print("Motor Speed:", motor_speed)

        # Automatic motor operation
        if fan_status:

            run_stepper(
                MOTOR_RUN_TIME,
                motor_speed
            )

        else:

            stop_motor()

        # ThingSpeak cloud upload
        current_time = time.ticks_ms()

        if time.ticks_diff(
            current_time, last_upload
        ) >= UPLOAD_INTERVAL:

            upload_data(
                temperature,
                humidity,
                alert_code,
                fan_status,
                motor_speed
            )

            last_upload = time.ticks_ms()

        print("\nNext sensor check in approximately 2 seconds...")

    except OSError as error:

        print("Sensor Error:", error)

        step_pin.value(0)
        fan_led.value(0)

        time.sleep(5)

    except Exception as error:

        print("System Error:", error)

        step_pin.value(0)

        time.sleep(5)
