# LED Controller

A modular Python system for controlling SP614E LED strips via Bluetooth Low Energy (BLE). This project was reverse-engineered to work with SP614E LED controllers and supports both simple LED control and audio-reactive lighting modes.

## Features

- **Simple LED Control**: Set predefined colors or custom RGB values
- **Music Reactive Mode**: Audio-reactive lighting that responds to music intensity
- **Modular Architecture**: Clean separation of BLE, audio processing, and control logic
- **Interactive Mode**: Command-line interface for testing and control
- **Cross-Platform**: Works on Windows, macOS, and Linux

## Hardware Requirements

- **SP614E LED Controller**: The target LED controller (reverse-engineered protocol)
- **Bluetooth Low Energy**: BLE-capable device for communication
- **Audio Input**: For music reactive mode (recommended: VB-Audio Virtual Cable)

## Installation

### Prerequisites

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install bleak pyaudio numpy
```

### Windows Setup

For Windows BLE support, the system will automatically configure the required settings.

### Audio Setup (for Music Mode)

1. Install [VB-Audio Virtual Cable](https://vb-audio.com/Cable/) for audio routing
2. Set your system audio output to "CABLE Input"
3. The LED controller will listen to "CABLE Output" for audio input

## Quick Start

### List Available Audio Devices

```bash
python main.py list-devices
```

### Simple LED Control

```bash
# Set predefined colors
python main.py simple --color red
python main.py simple --color green
python main.py simple --color white

# Power control
python main.py simple --power on
python main.py simple --power off

# Set custom RGB color
python main.py simple --rgb 255 0 0 --brightness 200

# Interactive mode
python main.py simple
```

### Music Reactive Mode

```bash
python main.py music
```

## Configuration

### BLE Device Settings

### Device Configuration

**Important**: Sensitive configuration values (MAC address and audio device index) are stored in a separate file that is ignored by git for security.

1. **Copy the configuration template:**
   ```bash
   cp config_sensitive.example.py config_sensitive.py
   ```

2. **Edit `config_sensitive.py` with your device values:**
   ```python
   # BLE LED Configuration
   MAC_ADDRESS = "AA:BB:CC:DD:EE:FF"  # Replace with your SP614E device MAC
   
   # Audio Configuration  
   INPUT_DEVICE_INDEX = 1  # Replace with your Virtual Cable device index
   ```

3. **Find your audio device index:**
   ```bash
   python main.py list-devices
   ```

### Other Settings

Edit `led_controller/config.py` for non-sensitive configuration:

```python
# Audio Configuration
CHUNK = 2048
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
```

### LED Behavior Settings

```python
# Brightness Control
MIN_BRIGHTNESS_PERCENT = 10   # Minimum brightness (10%)
MAX_BRIGHTNESS_PERCENT = 95   # Maximum brightness (95%)

# Audio Reactive Parameters
HUE_SHIFT_SPEED = 0.0001      # Color cycle speed
INTENSITY_CHANGE_SENSITIVITY = 0.05  # Audio sensitivity
MAX_HUE_CHANGE = 0.15         # Maximum color change per frame
```

## Usage Examples

### Command Line Interface

```bash
# Show help
python main.py --help

# Simple mode help
python main.py simple --help

# Music mode help
python main.py music --help
```

### Interactive Mode

```bash
python main.py simple
```

Available commands in interactive mode:
- `red`, `green`, `white` - Predefined colors
- `on`, `off` - Power control
- `rgb <r> <g> <b> [brightness]` - Custom RGB color
- `quit` - Exit

### Programmatic Usage

```python
from led_controller.ble.client import LEDClient
from led_controller.modes import simple, music

# Simple LED control
async with LEDClient() as client:
    await client.send_color(255, 0, 0, 200)  # Red with brightness 200
    await client.send_off()

# Music reactive mode
await music.run_music_mode()
```

## Architecture

### Package Structure

```
led_controller/
├── config.py              # Main configuration (imports sensitive values)
├── ble/                   # BLE communication
│   ├── client.py         # LEDClient class
│   └── commands.py       # Command utilities
├── audio/                 # Audio processing
│   ├── processor.py      # AudioProcessor class
│   └── reactive.py        # AudioReactiveController class
└── modes/                 # Operation modes
    ├── simple.py         # Simple LED control
    └── music.py          # Music reactive mode

# Configuration files (in project root)
config_sensitive.example.py # Template for sensitive configuration
config_sensitive.py        # Your actual sensitive values (git-ignored)
.gitignore                 # Git ignore file
```

### Key Components

- **LEDClient**: High-level BLE communication wrapper
- **AudioProcessor**: Handles audio stream processing and RMS calculation
- **AudioReactiveController**: Manages color changes based on audio intensity
- **Simple Mode**: Basic LED control with predefined and custom colors
- **Music Mode**: Audio-reactive lighting with color cycling

## SP614E Protocol Details

This project was reverse-engineered to work with SP614E LED controllers. The protocol uses:

- **BLE Service**: Standard BLE communication
- **Characteristic UUID**: `0000ffe1-0000-1000-8000-00805f9b34fb`
- **Command Format**: `13 04 RR GG BB Brightness`
  - `13 04`: Command prefix
  - `RR`: Red value (hex)
  - `GG`: Green value (hex)
  - `BB`: Blue value (hex)
  - `Brightness`: Brightness value (hex)

### Example Commands

```
Red LED:    1304ff000064
Green LED:  130400ff0064
White LED:  1304ffffffff64
Off:        130400000025
```

## Troubleshooting

### Connection Issues

1. **Device not found**: Check MAC address in config
2. **Connection timeout**: Ensure device is powered on and in range
3. **Permission denied**: Grant Bluetooth permissions

### Audio Issues

1. **No audio input**: Check INPUT_DEVICE_INDEX in config
2. **Virtual Cable not working**: Verify VB-Audio installation
3. **Audio not detected**: Use `list-devices` to find correct device index

### LED Issues

1. **LEDs not responding**: Check BLE connection and command format
2. **Wrong colors**: Verify RGB values (0-255 range)
3. **Brightness issues**: Check MIN/MAX_BRIGHTNESS settings

## Development

### Running Tests

```bash
# Test BLE connection
python main.py simple --color red

# Test audio processing
python main.py list-devices

# Test music mode
python main.py music
```

### Adding New Features

1. **New LED Commands**: Add to `led_controller/ble/commands.py`
2. **New Audio Effects**: Extend `led_controller/audio/reactive.py`
3. **New Modes**: Create new files in `led_controller/modes/`

## License

This project is for educational and personal use. The SP614E protocol was reverse-engineered through analysis of BLE communication patterns.

## Contributing

Contributions are welcome! Please ensure:

1. Code follows the existing modular structure
2. New features include appropriate documentation
3. Configuration changes are backward compatible
4. Test all modes before submitting

## Acknowledgments

- **SP614E LED Controller**: Reverse-engineered protocol implementation
- **VB-Audio**: Virtual Cable for audio routing
- **Bleak**: Python BLE library
- **PyAudio**: Audio processing library
