#!/bin/bash

# Get the absolute path of the current directory
APP_DIR="$(pwd)"

echo "Installing USB Tablet Annotator..."

# 1. Create Python Virtual Environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Failed to create venv. Please install python3-venv:"
        echo "   sudo apt install python3-venv   (Debian/Ubuntu)"
        echo "   sudo dnf install python3        (Fedora)"
        exit 1
    fi
fi

# 2. Install Python dependencies
echo "Installing Python dependencies..."
./venv/bin/pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies."
    exit 1
fi

# 3. Generate the .desktop file with dynamic paths
cat > UsbTabletAnnotator.desktop << EOL
[Desktop Entry]
Version=1.0
Name=USB Tablet Annotator
Comment=Use Android Tablet to annotate over PC Screen
Exec=$APP_DIR/launch.sh
Icon=input-tablet
Terminal=false
Type=Application
Categories=Graphics;Utility;
EOL

# 4. Make scripts executable
chmod +x launch.sh
chmod +x start_usb.sh
chmod +x UsbTabletAnnotator.desktop

# 5. Install to user applications directory
mkdir -p ~/.local/share/applications
cp UsbTabletAnnotator.desktop ~/.local/share/applications/

echo "✅ App Installed!"
echo "You can now find 'USB Tablet Annotator' in your System Menu."
