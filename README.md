# AquaShield: Smart Water Contamination System

## Project Overview
AquaShield is a cloud-native IoT solution designed to monitor water contamination in real-time. By utilizing a distributed architecture, the system collects chemical and physical data from water sources and transmits it to a centralized analytics dashboard. The system provides instant risk scoring and automated alerts (Email/SMS) to ensure public safety.

## System Architecture
The project follows a modular 3-tier architecture:

1. **Perception Layer (Edge):** ESP32 microcontroller interfaced with pH, TDS, Turbidity, and Temperature sensors. It utilizes a **Median Filter** algorithm to eliminate sensor noise before transmission.
2. **Transport Layer:** Data is serialized into **JSON** format and transmitted via **HTTP POST** requests to a cloud-based REST API.
3. **Application Layer:** A **FastAPI** backend manages data ingestion and storage in a **SQLite** database, while a **Streamlit** frontend renders real-time telemetry and risk scoring.

## Key Features
* **Live Telemetry Dashboard:** Real-time visualization of water parameters using Plotly.
* **Intelligent Risk Scoring:** A mathematical risk engine that evaluates contamination levels based on weighted safety thresholds.
* **Automated Alerting System:** Instant notifications via Email/SMS when parameters exceed critical safety limits (e.g., pH < 6.5 or Turbidity > 5 NTU).
* **Data Persistence:** Historical logging for long-term trend analysis and future Machine Learning model training.

## Tech Stack
* **Hardware:** ESP32, Analog pH Sensor, TDS Sensor, Turbidity Sensor, DS18B20 Temperature Sensor.
* **Firmware:** C++ (Arduino Framework).
* **Backend:** Python, FastAPI, SQLAlchemy.
* **Frontend:** Streamlit, Plotly.
* **Database:** SQLite.

## Dasboard
<img width="1910" height="992" alt="image" src="https://github.com/user-attachments/assets/7e5a12c5-414a-4053-8065-63f10b23cf31" />

## Installation & Setup

### Hardware Setup
1. Connect sensors to the ESP32 (pH: GPIO35, TDS: GPIO36, Turbidity: GPIO34).
2. Update the `WiFi_SSID` and `WiFi_PASSWORD` in the Arduino code.
3. Flash the code using Arduino IDE.

### Software Setup
1. Clone the repository:
   ```bash
   git clone [https://github.com/pranavs-git1/water-quality-monitor.git](https://github.com/pranavs-git1/water-quality-monitor.git)

**Developed by: Pranav Swarnkar**.

**Academic Institution: IES IPS Academy, Indore**.

**Specialization: B.Tech in Computer Science & Engineering (Data Science)**.
