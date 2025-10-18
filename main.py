#!/usr/bin/env python3
"""
Unified LED Controller Entry Point

A modular LED control system supporting both simple commands and audio-reactive modes.

Usage:
    python main.py simple --color red
    python main.py simple --rgb 255 0 0 --brightness 100
    python main.py music
    python main.py list-devices
"""

import sys
import argparse
import asyncio
from led_controller.modes import simple, music
from led_controller.ble.client import LEDClient
from led_controller import config


def list_audio_devices():
    """List all available audio input devices."""
    import pyaudio
    
    p = pyaudio.PyAudio()
    print("Available audio input devices:")
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:
            print(f"Index {i}: {info['name']} (Channels: {info['maxInputChannels']})")
    p.terminate()


async def run_simple_mode(args):
    """Run simple LED control mode."""
    if args.color:
        # Predefined colors
        color_commands = {
            'red': '1304ff000064',
            'green': '130400ff0064', 
            'white': '1304ffffffff64'
        }
        
        if args.color.lower() in color_commands:
            async with LEDClient(args.mac) as client:
                if client.is_connected:
                    print(f"Setting LED to {args.color}")
                    await client.send_command(color_commands[args.color.lower()])
                    print("Command sent successfully.")
                else:
                    print("Failed to connect to LED device.")
        else:
            print(f"Unknown color: {args.color}")
            print("Available colors: red, green, white")
    
    elif args.power:
        # Power control
        power_commands = {
            'on': config.COMMAND_TURN_ON,
            'off': config.COMMAND_TURN_OFF
        }
        
        async with LEDClient(args.mac) as client:
            if client.is_connected:
                print(f"Turning LED {args.power}")
                await client.send_command(power_commands[args.power])
                print("Power command sent successfully.")
            else:
                print("Failed to connect to LED device.")
    
    elif args.rgb:
        # Custom RGB color
        r, g, b = args.rgb
        brightness = args.brightness or config.MAX_BRIGHTNESS_VAL
        
        async with LEDClient(args.mac) as client:
            if client.is_connected:
                print(f"Setting LED to RGB({r}, {g}, {b}) with brightness {brightness}")
                await client.send_color(r, g, b, brightness)
                print("Color command sent successfully.")
            else:
                print("Failed to connect to LED device.")
    
    else:
        # Interactive mode
        await simple.interactive_mode(args.mac)


async def run_music_mode(args):
    """Run music reactive mode."""
    await music.run_music_mode(args.mac)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="LED Controller - Modular LED control system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py simple --color red
  python main.py simple --rgb 255 0 0 --brightness 100
  python main.py simple  # Interactive mode
  python main.py music
  python main.py list-devices
        """
    )
    
    subparsers = parser.add_subparsers(dest='mode', help='LED control mode')
    
    # Simple mode
    simple_parser = subparsers.add_parser('simple', help='Simple LED control mode')
    simple_group = simple_parser.add_mutually_exclusive_group()
    simple_group.add_argument('--color', choices=['red', 'green', 'white'], 
                             help='Set predefined color')
    simple_group.add_argument('--rgb', nargs=3, type=int, metavar=('R', 'G', 'B'),
                             help='Set custom RGB color (0-255)')
    simple_group.add_argument('--power', choices=['on', 'off'], 
                             help='Power control (turn on/off LED device)')
    simple_parser.add_argument('--brightness', type=int, metavar='BRIGHTNESS',
                              help='Brightness level (0-255)')
    simple_parser.add_argument('--mac', default=config.MAC_ADDRESS,
                              help=f'BLE device MAC address (default: {config.MAC_ADDRESS})')
    
    # Music mode
    music_parser = subparsers.add_parser('music', help='Music reactive LED mode')
    music_parser.add_argument('--mac', default=config.MAC_ADDRESS,
                             help=f'BLE device MAC address (default: {config.MAC_ADDRESS})')
    
    # List devices mode
    subparsers.add_parser('list-devices', help='List available audio input devices')
    
    args = parser.parse_args()
    
    if not args.mode:
        parser.print_help()
        return
    
    # Handle Windows BLE setup
    if sys.platform == "win32":
        try:
            from bleak.backends.winrt.util import allow_sta
            allow_sta()
        except ImportError:
            pass
    
    try:
        if args.mode == 'list-devices':
            list_audio_devices()
        elif args.mode == 'simple':
            asyncio.run(run_simple_mode(args))
        elif args.mode == 'music':
            asyncio.run(run_music_mode(args))
    except KeyboardInterrupt:
        print("\nScript terminated by user (Ctrl+C).")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
