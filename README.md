# USB Tablet Annotator ✍️📱➡️💻

Turn your Android Tablet (e.g. Huawei Papermate) into a direct screen digitizer/annotator for your PC.
This project creates a transparent overlay on your PC screen and allows you to draw directly over any application in real-time with near-zero latency over a USB connection.

## Features
- 🚀 **Zero Latency**: Uses USB tethering (`adb reverse`), not Wi-Fi.
- 🎨 **Full-Screen Transparent Overlay**: PyQt5-based overlay that is transparent to mouse clicks (click-through) so you can interact with your PC normally while annotations float on top.
- ✏️ **Pencil Only Mode**: Rejects finger touches and only accepts stylus/pencil input.
- 📐 **Proportional Scaling**: Automatically scales pen thickness and drawing coordinates to perfectly match your PC screen.

## Prerequisites
- **Android Tablet** with "USB Debugging" enabled.
- **Stylus / Pencil** for the tablet.
- **USB Cable**.
- **Python 3.8+** installed.
- **ADB** (`android-tools`) installed.
- **PyQt5** dependencies.

## Installation (Linux)

1. **Clone the repo:**
   ```bash
   git clone https://github.com/alhassanmohamed2/USB-Tablet-Annotator.git
   cd USB-Tablet-Annotator
   ```

2. **Run the Installer:**
   This will install dependencies, create a Virtual Environment, and add a shortcut to your Application Menu.
   ```bash
   ./install.sh
   ```

## Usage

1. **Connect your Tablet** via USB.
2. Open **"USB Tablet Annotator"** from your App Menu (or run `./launch.sh`).
   - *This will instantly make your PC screen an annotatable canvas.*
3. On your **Tablet**:
   - Open Chrome and go to `http://localhost:3584`
   - Pick a color and start drawing with your stylus!

## License
MIT
