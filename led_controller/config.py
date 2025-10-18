"""
Configuration constants for LED Controller.

All configuration values extracted from the original music.py file.
Sensitive values (MAC_ADDRESS, INPUT_DEVICE_INDEX) are imported from config_sensitive.py
which is required for operation.
"""

import pyaudio

# Import sensitive configuration - required for operation
try:
    from config_sensitive import MAC_ADDRESS, INPUT_DEVICE_INDEX
except ImportError:
    print("ERROR: config_sensitive.py not found!")
    print("Copy config_sensitive.example.py to config_sensitive.py and update with your values.")
    print("Example: cp config_sensitive.example.py config_sensitive.py")
    exit(1)

# Validate sensitive configuration
if not MAC_ADDRESS:
    print("ERROR: Invalid MAC_ADDRESS in config_sensitive.py!")
    print("Please update MAC_ADDRESS with your actual SP614E device MAC address.")
    exit(1)

if not isinstance(INPUT_DEVICE_INDEX, int) or INPUT_DEVICE_INDEX < 0:
    print("ERROR: Invalid INPUT_DEVICE_INDEX in config_sensitive.py!")
    print("Please update INPUT_DEVICE_INDEX with your audio device index.")
    print("Use 'python main.py list-devices' to find the correct index.")
    exit(1)

# ===============================================
# === BLE LED CONFIGURATION ===
# ===============================================

CHARACTERISTIC_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb" 
BASE_PREFIX = "1304"  # Start of the command: "13 04 RR GG BB Brightness"

# ===============================================
# === AUDIO CONFIGURATION ===
# ===============================================
CHUNK = 2048
FORMAT = pyaudio.paInt16
CHANNELS = 1         
RATE = 44100

# ===============================================
# === LOGGING CONFIGURATION ===
# ===============================================

DEBUG_LOGGING = False

# ===============================================
# === VISUALIZATION PARAMETERS ===
# ===============================================

MAX_RMS = 8000  # Calibration for loudness (increased for less sensitivity)

# Brightness percentages (0-100)
MIN_BRIGHTNESS_PERCENT = 10  # 10% minimum brightness
MAX_BRIGHTNESS_PERCENT = 95  # 95% maximum brightness

# Calculate actual brightness values
MIN_BRIGHTNESS_VAL = int(255 * MIN_BRIGHTNESS_PERCENT / 100)  # 25 (10%)
MAX_BRIGHTNESS_VAL = int(255 * MAX_BRIGHTNESS_PERCENT / 100)  # 242 (95%)

# ===============================================
# === AUDIO REACTIVE PARAMETERS ===
# ===============================================

# 1. SLOW COLOR SHIFT: The color will slowly cycle even without audio changes.
HUE_SHIFT_SPEED = 0.0001  # Speed of the passive color cycle

# 2. INTENSITY CHANGE DETECTION: Color changes based on how much audio intensity changes
INTENSITY_CHANGE_SENSITIVITY = 0.05  # How sensitive to intensity changes (0.1 = very sensitive, 1.0 = less sensitive)
MAX_HUE_CHANGE = 0.15  # Maximum hue change per frame (prevents too dramatic changes)

# ===============================================
# === SILENCE DETECTION ===
# ===============================================

SILENCE_THRESHOLD = 500  # RMS threshold below which audio is considered silence

# ===============================================
# === LED UPDATE RATE CONTROL ===
# ===============================================

LED_UPDATE_INTERVAL = 0.02  # Update LEDs every 20ms (50 FPS)

# ===============================================
# === BRIGHTNESS SMOOTHING ===
# ===============================================

BRIGHTNESS_SMOOTHING_SAMPLES = 5
MAX_BRIGHTNESS_CHANGE = 90  # Maximum brightness change per frame (only limits extreme changes)

# ===============================================
# === PREDEFINED COMMANDS ===
# ===============================================

# Power control commands
COMMAND_TURN_ON = "0F0101"
COMMAND_TURN_OFF = "0F0000"

# Simple color commands (from main.py)
COMMAND_RED = "1304ff000064"
COMMAND_GREEN = "130400ff0064"
COMMAND_WHITE = "1304ffffffff64"
COMMAND_OFF = f"{BASE_PREFIX}000000{MIN_BRIGHTNESS_VAL:02x}"
