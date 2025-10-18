"""
BLE command utilities for LED control.

Provides functions for building and converting LED commands.
"""

from .. import config


def hex_string_to_bytes(hex_string: str) -> bytes:
    """Converts a command string into a byte array."""
    return bytes.fromhex(hex_string)


def build_color_command(r: int, g: int, b: int, brightness: int) -> str:
    """
    Build a color command string from RGB values and brightness.
    
    Args:
        r: Red value (0-255)
        g: Green value (0-255) 
        b: Blue value (0-255)
        brightness: Brightness value (0-255)
        
    Returns:
        Hex command string
    """
    r_hex = f"{r:02x}"
    g_hex = f"{g:02x}"
    b_hex = f"{b:02x}"
    brightness_hex = f"{brightness:02x}"
    
    return config.BASE_PREFIX + r_hex + g_hex + b_hex + brightness_hex


def build_color_command_from_hex(r_hex: str, g_hex: str, b_hex: str, brightness_hex: str) -> str:
    """
    Build a color command string from hex RGB values and brightness.
    
    Args:
        r_hex: Red value as hex string (e.g., "FF")
        g_hex: Green value as hex string (e.g., "00")
        b_hex: Blue value as hex string (e.g., "FF")
        brightness_hex: Brightness value as hex string (e.g., "64")
        
    Returns:
        Hex command string
    """
    return config.BASE_PREFIX + r_hex + g_hex + b_hex + brightness_hex


# Predefined commands
COMMAND_TURN_ON = config.COMMAND_TURN_ON
COMMAND_TURN_OFF = config.COMMAND_TURN_OFF
COMMAND_RED = config.COMMAND_RED
COMMAND_GREEN = config.COMMAND_GREEN
COMMAND_WHITE = config.COMMAND_WHITE
COMMAND_OFF = config.COMMAND_OFF
