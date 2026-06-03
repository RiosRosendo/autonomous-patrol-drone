# Autonomous Patrol Drone — Tello Robomaster TT

## Project Overview

Autonomous patrol drone system for perimeter surveillance with real-time intruder detection using computer vision.

### Key Features
- **Autonomous Navigation**: 2×2 m square perimeter patrol
- **Intruder Detection**: Real-time person detection via OpenCV/YOLO
- **Alert System**: Automated stop and alarm when intruder detected (<1m)
- **Flight Control**: Quadrotor kinematics and trajectory planning

---

## Performance Metrics
| Metric | Value |
|--------|-------|
| Detection Range | < 1 meter |
| Flight Time | ~15 minutes |
| Perimeter | 2×2 m square |
| Detection FPS | 30 Hz |

---

## Tech Stack

### Core
- **Tello SDK** (Drone Control)
- **DJI Robomaster TT** (UAV Platform)

### Computer Vision & AI
- **Python 3.x**
- **OpenCV** (Real-time Processing)
- **YOLO** / **Computer Vision** (Person Detection)

### Development
- **Tello Python SDK**

---

## Prerequisites

- Tello / Robomaster TT Drone
- Python 3.6+
- OpenCV (`pip install opencv-python`)
- YOLO weights (optional, for enhanced detection)
- Tello SDK

---

## Installation

```bash
# Clone the repository
git clone https://github.com/RiosRosendo/autonomous-patrol-drone.git
cd autonomous-patrol-drone

# Install dependencies
pip install opencv-python numpy

# Optional: Install YOLO for better detection
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install ultralytics
```

---

## Usage

### Basic Patrol
```bash
python flight_circle.py
```

### Color Tracking Mode
```bash
python colortrack.py
```

### Flight with Camera
```bash
python camcircle.py
```

### Intruder Detection
```bash
python politzia.py
```

### Test Connection
```bash
python check_connection.py
```

---

## File Structure

```
autonomous-patrol-drone/
├── flight_circle.py       # Basic autonomous circular patrol
├── colortrack.py          # Color-based object tracking
├── camcircle.py           # Circular flight with camera feed
├── politzia.py            # Intruder detection & alert system
├── check_connection.py     # Connection verification
├── flycolor.py            # Color detection flight control
├── flight_circle.mp4      # Demo video
└── README.md
```

---

## Project Workflow

```
Start Drone
    ↓
Autonomous Patrol (Square Perimeter)
    ↓
Real-time Person Detection (OpenCV/YOLO)
    ↓
Intruder Detected? 
├─→ YES: Stop + Alert
└─→ NO: Continue Patrol
    ↓
Resume Patrol
```

---

## Demo Video
📹 [Watch the autonomous patrol in action](https://youtube.com/shorts/scqwJ-qq8m8)

---

## References
- [Tello SDK Documentation](https://github.com/dji-sdk/Tello-Python)
- [OpenCV Documentation](https://docs.opencv.org/)
- [YOLO Real-time Detection](https://github.com/ultralytics/yolov5)

---

## License
MIT License - See LICENSE file for details

---

## Contact
📧 Email: delosriosrosendo@gmail.com  
🔗 GitHub: [@RiosRosendo](https://github.com/RiosRosendo)  
🔗 LinkedIn: [delosriosrosendo](https://linkedin.com/in/delosriosrosendo)
