# HomeSense – Smart Home IoT Monitoring System

HomeSense is an ESP32-based smart home environment
monitoring and automation system.

## Overview

The system monitors room temperature and humidity
using a DHT22 sensor and automatically controls
connected devices based on environmental conditions.

## Features

- Real-time temperature monitoring
- Real-time humidity monitoring
- Automatic environment alerts
- Automatic fan control
- LED status indication
- A4988 stepper motor control
- ThingSpeak cloud integration
- Live web-based monitoring dashboard
- Historical sensor data visualization

## Hardware Components

- ESP32 development board
- DHT22 temperature and humidity sensor
- A4988 stepper motor driver
- Stepper motor
- LED and current-limiting resistor
- Fan control components
- Jumper wires

## Software & Technologies

- MicroPython
- HTML5
- CSS3
- JavaScript
- Chart.js
- ThingSpeak
- Wokwi Simulator

## System Architecture

ESP32 + DHT22
      |
      v
Environmental Monitoring
      |
      v
Automation and Device Control
      |
      v
ThingSpeak Cloud
      |
      v
HomeSense Web Dashboard

## Installation

1. Download or clone this repository.
2. Open the firmware folder.
3. Configure your Wi-Fi and ThingSpeak credentials.
4. Upload main.py to your ESP32 or run the
   simulation in Wokwi.
5. Open dashboard/index.html using a local server.
6. Check the ThingSpeak channel for live data.

## Project Screenshots

See the screenshots folder.

## Developer

Developed as an IoT project by a CSE student.

## License

MIT License.
