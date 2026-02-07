# Monitor Profile Switcher for Linux (X11)

A lightweight system tray application for Linux (X11/KDE Plasma) that allows you to save and switch between monitor profiles (snapshots of your `xrandr` configuration).

This mimics the behavior of "Monitor Profile Switcher" on Windows, allowing you to quickly switch between setups like "Mirror Left/Center", "Single Monitor", or "Multi-Monitor Workspace".

## Features

- **System Tray Icon**: Quick access to saved profiles via a context menu.
- **Profile Capture**: Save your current monitor arrangement with a single click.
- **Dry Run Mode**: Safely preview the `xrandr` commands before applying them.
- **Persistent Storage**: Profiles are stored in `~/.config/monitor-profile-switcher/profiles.json`.

## Requirements

- **Python 3**
- **PyQt6** (`python3-pyqt6`)
- **xrandr**

## Installation

### 1. Install Dependencies

On Ubuntu/Kubuntu/Debian:
```bash
sudo apt update
sudo apt install python3-pyqt6 x11-xserver-utils
```

### 2. Installation using the script

The easiest way to install is to use the provided `install.sh` script. It will link the program to your `~/.local/bin` and create a start menu entry.

```bash
git clone https://github.com/yourusername/monitor-profile-switcher.git
cd monitor-profile-switcher
chmod +x install.sh
./install.sh
```

### 3. Manual Installation (Optional)

If you prefer to do it manually:

1. Link the script:
   ```bash
   mkdir -p ~/.local/bin
   ln -sf $(pwd)/monitor_switcher.py ~/.local/bin/monitor-switcher
   chmod +x monitor_switcher.py
   ```

2. Create a desktop entry in `~/.local/share/applications/monitor-switcher.desktop` with the following content (adjust paths):
   ```ini
   [Desktop Entry]
   Name=Monitor Profile Switcher
   Exec=python3 /path/to/monitor_switcher.py
   Icon=video-display
   Type=Application
   ```

## Usage

1. **Launch**: Start the application from your start menu or run `./monitor_switcher.py &`.
2. **Save**: Right-click the monitor icon in the system tray and select **Save Current Profile...**.
3. **Switch**: Select a profile from the menu. Changes are applied immediately by default.
4. **Dry Run**: To safely preview changes without applying them, check **Dry Run Mode** in the menu or start the application with the `--dry-run` flag.

## License

MIT License - see [LICENSE](LICENSE) for details.
