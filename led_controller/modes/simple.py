"""
Simple LED control mode.

Provides basic LED control functionality for testing and simple commands.
"""

import asyncio
from ..ble.client import LEDClient
from ..ble import commands


async def send_simple_command(command_hex: str, mac_address: str = None):
    """
    Send a simple command to the LED device.
    
    Args:
        command_hex: Hex command string to send
        mac_address: BLE device MAC address (uses config default if None)
    """
    async with LEDClient(mac_address) as client:
        if client.is_connected:
            success = await client.send_command(command_hex)
            if success:
                print("Command sent successfully.")
            else:
                print("Failed to send command.")
        else:
            print("Failed to connect to LED device.")


async def send_color_command(r: int, g: int, b: int, brightness: int = None, mac_address: str = None):
    """
    Send a color command to the LED device.
    
    Args:
        r: Red value (0-255)
        g: Green value (0-255)
        b: Blue value (0-255)
        brightness: Brightness value (0-255), uses max brightness if None
        mac_address: BLE device MAC address (uses config default if None)
    """
    async with LEDClient(mac_address) as client:
        if client.is_connected:
            success = await client.send_color(r, g, b, brightness)
            if success:
                print("Color command sent successfully.")
            else:
                print("Failed to send color command.")
        else:
            print("Failed to connect to LED device.")


async def interactive_mode(mac_address: str = None):
    """
    Interactive mode for testing LED commands with persistent connection.
    
    Args:
        mac_address: BLE device MAC address (uses config default if None)
    """
    print("Interactive LED Control Mode")
    print("Available commands:")
    print("  red, green, white - Predefined colors")
    print("  on - Turn on LED device")
    print("  off - Turn off LED device")
    print("  rgb <r> <g> <b> [brightness] - Custom RGB color")
    print("  quit - Exit")
    print()
    
    # Use persistent connection for all commands
    async with LEDClient(mac_address) as client:
        if not client.is_connected:
            print("Failed to connect to LED device.")
            return
            
        print("Connected to LED device. Ready for commands.")
        print()
        
        while True:
            try:
                command = input("Enter command: ").strip().lower()
                
                if command == "quit":
                    break
                elif command == "red":
                    success = await client.send_command(commands.COMMAND_RED)
                    print("Command sent successfully." if success else "Failed to send command.")
                elif command == "green":
                    success = await client.send_command(commands.COMMAND_GREEN)
                    print("Command sent successfully." if success else "Failed to send command.")
                elif command == "white":
                    success = await client.send_command(commands.COMMAND_WHITE)
                    print("Command sent successfully." if success else "Failed to send command.")
                elif command == "on":
                    success = await client.send_command(commands.COMMAND_TURN_ON)
                    print("Command sent successfully." if success else "Failed to send command.")
                elif command == "off":
                    success = await client.send_command(commands.COMMAND_TURN_OFF)
                    print("Command sent successfully." if success else "Failed to send command.")
                elif command.startswith("rgb "):
                    try:
                        parts = command.split()
                        if len(parts) >= 4:
                            r = int(parts[1])
                            g = int(parts[2])
                            b = int(parts[3])
                            brightness = int(parts[4]) if len(parts) > 4 else None
                            success = await client.send_color(r, g, b, brightness)
                            print("Color command sent successfully." if success else "Failed to send color command.")
                        else:
                            print("Usage: rgb <r> <g> <b> [brightness]")
                    except ValueError:
                        print("Invalid RGB values. Use integers 0-255.")
                else:
                    print("Unknown command. Try: red, green, white, on, off, rgb, or quit")
                    
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")
        
        print("Disconnecting from LED device...")


def run_interactive_mode(mac_address: str = None):
    """Run interactive mode (synchronous wrapper)."""
    asyncio.run(interactive_mode(mac_address))
