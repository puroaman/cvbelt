import json
import os

SETTINGS_FILE = "settings.json"
default_settings = {
    "camera_index": 0,
    "width": 640,
    "height": 480,
    "fps": 10
}

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r") as f:
                data= json.load(f)
                return {**default_settings, **data}

        except:
            pass
    return default_settings.copy()

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(settings, f, indent=4)
    except:
        pass
