from monitor_switcher import MonitorSwitcher
import json

def test_logic():
    switcher = MonitorSwitcher()
    
    print("Testing get_current_state...")
    state = switcher.get_current_state()
    print(f"Current State: {json.dumps(state, indent=2)}")
    
    if state:
        print("\nTesting apply_profile (Dry Run)...")
        switcher.profiles["test_profile"] = state
        switcher.apply_profile("test_profile")
    else:
        print("Failed to get current state.")

if __name__ == "__main__":
    test_logic()
