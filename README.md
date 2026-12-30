# Muscat Smart Villa

Complete smart-home automation for a private villa in Muscat, Oman: lighting, air conditioning, curtains, gate, intercom and CCTV controlled from wall panels, mobile app and voice — with scenes for everyday living.

## Overview
The villa is divided into zones (majlis, living, bedrooms, kitchen, garden, pool). Each zone has smart switches, AC control and sensors, all unified in one automation controller with local control even if the internet drops.

## Features
- Lighting scenes: Welcome, Movie, Dinner, Night, Away
- AC scheduling and temperature control per room
- Motorized curtains and blinds with sunrise/sunset automation
- Smart gate + video intercom with mobile answering
- CCTV integration with motion alerts
- Presence simulation while travelling
- Energy monitoring for AC and lighting circuits

## Tech Stack
- KNX / Zigbee / Wi-Fi smart devices, Home Assistant compatible
- Python automation engine (`smart_home.py`): devices, scenes, schedules
- Mobile app + wall touch panels + voice assistants

## Project Structure
```
smart_home.py   # Device model, scenes, schedules and villa controller
README.md
```

## Getting Started
```bash
git clone https://github.com/alhusseineldaw/muscat-smart-villa.git
cd muscat-smart-villa
python3 smart_home.py
```
The demo builds the villa, runs the Welcome and Movie scenes and prints device states.

## Installation Notes
- Structured cabling: Cat6 to every room, central rack with PoE switch
- UPS backup for controller, network and CCTV
- Labelled distribution board and as-built documentation handed over

## Roadmap
- Solar + battery integration and load shifting
- Water leak and smoke sensors with auto shut-off

## Author
Alhussein Eldaw — Rawabi Systems, Muscat, Oman
GitHub: https://github.com/alhusseineldaw
