"""
BLE client wrapper for LED control.

Provides a high-level interface for BLE communication with LED devices.
"""

import asyncio
from bleak import BleakClient
from . import commands
from .. import config


class LEDClient:
    """BLE client wrapper for LED control operations."""
    
    def __init__(self, mac_address: str = None, characteristic_uuid: str = None):
        """
        Initialize LED client.
        
        Args:
            mac_address: BLE device MAC address (uses config default if None)
            characteristic_uuid: BLE characteristic UUID (uses config default if None)
        """
        self.mac_address = mac_address or config.MAC_ADDRESS
        self.characteristic_uuid = characteristic_uuid or config.CHARACTERISTIC_UUID
        self.client = None
        self._connected = False
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.disconnect()
    
    async def connect(self, timeout: float = 10.0) -> bool:
        """
        Connect to the BLE device.
        
        Args:
            timeout: Connection timeout in seconds
            
        Returns:
            True if connected successfully, False otherwise
        """
        try:
            self.client = BleakClient(self.mac_address)
            await asyncio.wait_for(self.client.connect(), timeout=timeout)
            self._connected = self.client.is_connected
            return self._connected
        except asyncio.TimeoutError:
            print(f"Connection timeout to {self.mac_address}. Check if device is powered on and in range.")
            return False
        except Exception as e:
            print(f"Connection failed: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from the BLE device."""
        if self.client and self._connected:
            try:
                await self.client.disconnect()
            except Exception as e:
                print(f"Error during disconnect: {e}")
            finally:
                self._connected = False
    
    @property
    def is_connected(self) -> bool:
        """Check if client is connected."""
        return self._connected and self.client and self.client.is_connected
    
    async def send_command(self, command_hex: str) -> bool:
        """
        Send a command to the LED device.
        
        Args:
            command_hex: Hex command string
            
        Returns:
            True if command sent successfully, False otherwise
        """
        if not self.is_connected:
            print("Not connected to BLE device")
            return False
        
        try:
            command_bytes = commands.hex_string_to_bytes(command_hex)
            await self.client.write_gatt_char(
                self.characteristic_uuid,
                command_bytes,
                response=False
            )
            return True
        except Exception as e:
            print(f"BLE write error: {e}")
            return False
    
    async def send_color(self, r: int, g: int, b: int, brightness: int = None) -> bool:
        """
        Send a color command to the LED device.
        
        Args:
            r: Red value (0-255)
            g: Green value (0-255)
            b: Blue value (0-255)
            brightness: Brightness value (0-255), uses max brightness if None
            
        Returns:
            True if command sent successfully, False otherwise
        """
        if brightness is None:
            brightness = config.MAX_BRIGHTNESS_VAL
        
        command = commands.build_color_command(r, g, b, brightness)
        return await self.send_command(command)
    
    async def send_off(self) -> bool:
        """Turn off the LED device."""
        return await self.send_command(commands.COMMAND_OFF)
    
    async def send_red(self) -> bool:
        """Send red color command."""
        return await self.send_command(commands.COMMAND_RED)
    
    async def send_green(self) -> bool:
        """Send green color command."""
        return await self.send_command(commands.COMMAND_GREEN)
    
    async def send_white(self) -> bool:
        """Send white color command."""
        return await self.send_command(commands.COMMAND_WHITE)
    
    async def turn_on(self) -> bool:
        """Turn on the LED device."""
        return await self.send_command(commands.COMMAND_TURN_ON)
    
    async def turn_off(self) -> bool:
        """Turn off the LED device."""
        return await self.send_command(commands.COMMAND_TURN_OFF)