#!/usr/bin/env python3
import sys
import subprocess
import json
import os
import re
from PyQt6.QtWidgets import (QApplication, QSystemTrayIcon, QMenu, 
                             QInputDialog, QMessageBox)
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import QStandardPaths

import argparse

CONFIG_DIR = os.path.join(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.ConfigLocation), "monitor-profile-switcher")
CONFIG_FILE = os.path.join(CONFIG_DIR, "profiles.json")

class MonitorSwitcher:
    def __init__(self, dry_run=False):
        self.dry_run = dry_run
        self.profiles = self.load_profiles()
        self.setup_ui()

    def ensure_config_dir(self):
        if not os.path.exists(CONFIG_DIR):
            os.makedirs(CONFIG_DIR)

    def load_profiles(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading profiles: {e}")
        return {}

    def save_profiles(self):
        self.ensure_config_dir()
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self.profiles, f, indent=4)
        except Exception as e:
            print(f"Error saving profiles: {e}")

    def get_current_state(self):
        """Parses xrandr output to get current configuration."""
        try:
            output = subprocess.check_output(['xrandr', '--query', '--current']).decode('utf-8')
        except Exception as e:
            return None

        monitors = []
        # Match connected monitors
        pattern = re.compile(r'^(\S+)\s+(connected|disconnected)\s+(primary\s+)?(\d+x\d+\+\d+\+\d+)?')
        
        for line in output.splitlines():
            match = pattern.match(line)
            if match:
                name = match.group(1)
                status = match.group(2)
                is_primary = bool(match.group(3))
                geometry = match.group(4)
                
                if status == 'connected' and geometry:
                    monitors.append({
                        'name': name,
                        'primary': is_primary,
                        'geometry': geometry
                    })
                elif status == 'connected' and not geometry:
                    monitors.append({
                        'name': name,
                        'off': True
                    })
                elif status == 'disconnected':
                    monitors.append({
                        'name': name,
                        'off': True
                    })
        return monitors

    def save_current_profile(self):
        name, ok = QInputDialog.getText(None, "Save Profile", "Enter profile name:")
        if ok and name:
            state = self.get_current_state()
            if state:
                self.profiles[name] = state
                self.save_profiles()
                self.update_menu()
                QMessageBox.information(None, "Success", f"Profile '{name}' saved.")
            else:
                QMessageBox.warning(None, "Error", "Could not capture current monitor state.")

    def apply_profile(self, name):
        profile = self.profiles.get(name)
        if not profile:
            return

        cmd = ['xrandr']
        for m in profile:
            cmd.extend(['--output', m['name']])
            if m.get('off'):
                cmd.append('--off')
            else:
                # Basic parsing for xrandr command generation
                try:
                    res_parts = m['geometry'].split('+')
                    mode = res_parts[0]
                    pos_x = res_parts[1]
                    pos_y = res_parts[2]
                    cmd.extend(['--mode', mode])
                    cmd.extend(['--pos', f"{pos_x}x{pos_y}"])
                    if m.get('primary'):
                        cmd.append('--primary')
                except (IndexError, ValueError):
                    pass

        full_cmd = ' '.join(cmd)
        print(f"Action: Apply Profile '{name}'")
        print(f"Command: {full_cmd}")

        if self.dry_run:
            QMessageBox.information(None, "Dry Run", f"DRY RUN: Would execute:\n\n{full_cmd}")
        else:
            try:
                subprocess.run(cmd, check=True)
                QMessageBox.information(None, "Success", f"Profile '{name}' applied.")
            except Exception as e:
                QMessageBox.critical(None, "Error", f"Failed to apply profile: {e}")

    def setup_ui(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

        self.tray = QSystemTrayIcon(QIcon.fromTheme("video-display"), self.app)
        self.update_menu()
        self.tray.show()

    def update_menu(self):
        menu = QMenu()
        
        save_action = menu.addAction("Save Current Profile...")
        save_action.triggered.connect(self.save_current_profile)
        
        menu.addSeparator()
        
        if not self.profiles:
            no_profiles = menu.addAction("No profiles saved")
            no_profiles.setEnabled(False)
        else:
            for name in sorted(self.profiles.keys()):
                action = menu.addAction(name)
                action.triggered.connect(lambda checked, n=name: self.apply_profile(n))

        menu.addSeparator()

        dry_run_action = menu.addAction("Dry Run Mode")
        dry_run_action.setCheckable(True)
        dry_run_action.setChecked(self.dry_run)
        dry_run_action.triggered.connect(self.toggle_dry_run)

        clear_action = menu.addAction("Clear All Profiles")
        clear_action.triggered.connect(self.clear_profiles)

        menu.addSeparator()
        
        quit_action = menu.addAction("Exit")
        quit_action.triggered.connect(self.app.quit)

        self.tray.setContextMenu(menu)

    def toggle_dry_run(self, checked):
        self.dry_run = checked

    def clear_profiles(self):
        reply = QMessageBox.question(None, "Confirm", "Are you sure you want to clear all profiles?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.profiles = {}
            self.save_profiles()
            self.update_menu()

    def run(self):
        sys.exit(self.app.exec())

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Monitor Profile Switcher for X11")
    parser.add_argument("--dry-run", action="store_true", help="Start in Dry Run mode (don't apply changes)")
    args = parser.parse_args()
    
    switcher = MonitorSwitcher(dry_run=args.dry_run)
    switcher.run()
