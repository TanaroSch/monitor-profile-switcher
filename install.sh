#!/bin/bash

# Robust install script for Monitor Profile Switcher
# Fixed for POSIX sh compatibility where possible

INSTALL_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
# More portable way to get script directory
SOURCE_DIR="$(cd "$(dirname "$0")" && pwd)"
SCRIPT_SOURCE="$SOURCE_DIR/monitor_switcher.py"

echo "=== Monitor Profile Switcher Installer ==="

# 1. Check Dependencies
echo "Checking dependencies..."

if ! command -v xrandr > /dev/null 2>&1; then
    echo "Error: 'xrandr' not found. Please install it (e.g., sudo apt install x11-xserver-utils)."
    exit 1
fi

if ! command -v python3 > /dev/null 2>&1; then
    echo "Error: 'python3' not found."
    exit 1
fi

if ! python3 -c "import PyQt6" > /dev/null 2>&1; then
    echo "Warning: 'PyQt6' not found in current python environment."
    echo "Please install it: sudo apt install python3-pyqt6 (or pip install PyQt6)"
    # We continue, but let the user know
fi

# 2. Create directories
mkdir -p "$INSTALL_DIR"
mkdir -p "$DESKTOP_DIR"

# 3. Setup the script
echo "Linking application..."
if [ ! -f "$SCRIPT_SOURCE" ]; then
    echo "Error: Source script not found at $SCRIPT_SOURCE"
    exit 1
fi

ln -sf "$SCRIPT_SOURCE" "$INSTALL_DIR/monitor-switcher"
chmod +x "$SCRIPT_SOURCE"

# 4. Create desktop entry
echo "Creating desktop entry..."
cat > "$DESKTOP_DIR/monitor-switcher.desktop" <<EOF
[Desktop Entry]
Name=Monitor Profile Switcher
Comment=Save and switch between monitor profiles
Exec=python3 $INSTALL_DIR/monitor-switcher
Icon=video-display
Terminal=false
Type=Application
Categories=Settings;HardwareSettings;
StartupNotify=false
Keywords=monitor;screen;profile;switcher;xrandr;
EOF

# 5. Update desktop database
if command -v update-desktop-database > /dev/null 2>&1; then
    update-desktop-database "$DESKTOP_DIR"
fi

echo "=== Installation Complete ==="
echo "You can now launch 'Monitor Profile Switcher' from your application menu."
echo "Linked from: $SCRIPT_SOURCE"
echo "Binary link: $INSTALL_DIR/monitor-switcher"
