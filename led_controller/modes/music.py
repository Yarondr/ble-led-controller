"""
Music reactive LED control mode.

Provides audio-reactive LED control with color cycling and brightness mapping.
"""

import asyncio
import colorsys
import time
from ..ble.client import LEDClient
from ..ble import commands
from ..audio.processor import AudioProcessor
from ..audio.reactive import AudioReactiveController
from .. import config


class MusicMode:
    """Music reactive LED control mode."""
    
    def __init__(self, mac_address: str = None):
        self.mac_address = mac_address
        self.audio_processor = AudioProcessor()
        self.audio_controller = AudioReactiveController()
        
        # Global variables for color and audio tracking
        self.current_R_hex = "FF"
        self.current_G_hex = "00"
        self.current_B_hex = "00"
        self.current_hue = 0.0
        self.previous_rms = 0.0
        self.previous_command = ""
        self.last_led_update = 0
    
    async def run(self):
        """Run the music reactive mode."""
        try:
            # Connect to BLE Device first
            print(f"Connecting to LED strip at {self.mac_address}...")
            client = LEDClient(self.mac_address)
            connected = await client.connect()
            
            if not connected:
                print("Failed to connect to BLE device. Check MAC address and power.")
                return

            print(f"Connected to BLE device. Starting audio reactive mode...")
            
            # Start audio processing after BLE connection is established
            self.audio_processor.start()
            
            # Main BLE Loop
            while True:
                try:
                    # Get processed audio data from queue (non-blocking)
                    audio_data = self.audio_processor.get_audio_data()
                    if audio_data is None:
                        await asyncio.sleep(0.01)
                        continue
                    
                    rms, brightness_hex = audio_data
                    
                    # Calculate intensity change from previous frame
                    intensity_change = self.audio_controller.calculate_intensity_change(rms, self.previous_rms)
                    
                    # Get hue change based on intensity change
                    hue_change = self.audio_controller.get_hue_change_from_intensity(intensity_change)
                    
                    # Debug output
                    if config.DEBUG_LOGGING:
                        self.audio_controller.debug_output(rms, self.previous_rms, intensity_change, hue_change)
                    
                    # Only change colors if audio is above silence threshold
                    if rms > config.SILENCE_THRESHOLD:
                        # Update hue based on intensity change + slow drift
                        self.current_hue = (self.current_hue + hue_change + config.HUE_SHIFT_SPEED) % 1.0
                    else:
                        # In silence, only apply very slow drift (no intensity-based changes)
                        self.current_hue = (self.current_hue + config.HUE_SHIFT_SPEED) % 1.0
                    
                    # Convert hue to RGB
                    r_float, g_float, b_float = colorsys.hsv_to_rgb(self.current_hue, 1.0, 1.0)
                    
                    self.current_R_hex = f"{int(r_float * 255):02x}"
                    self.current_G_hex = f"{int(g_float * 255):02x}"
                    self.current_B_hex = f"{int(b_float * 255):02x}"
                    
                    # Update previous RMS for next frame
                    self.previous_rms = rms
                    
                    # Only update LEDs at the specified interval
                    current_time = time.time()
                    if current_time - self.last_led_update >= config.LED_UPDATE_INTERVAL:
                        # Build command
                        command_hex = commands.build_color_command_from_hex(
                            self.current_R_hex, 
                            self.current_G_hex, 
                            self.current_B_hex, 
                            brightness_hex
                        )
                        
                        # Only send if command is different from previous
                        if command_hex != self.previous_command:
                            success = await client.send_command(command_hex)
                            if success:
                                self.previous_command = command_hex
                                self.last_led_update = current_time
                    
                except Exception as e:
                    print(f"Error in main loop: {e}")
                    await asyncio.sleep(0.01)

        except Exception as e:
            print(f"\nAn error occurred during BLE operation: {e}")

        finally:
            # Cleanup
            print("\nStopping audio stream and cleaning up...")
            self.audio_processor.stop()
            
            # Send "off" command
            try:
                await client.send_off()
                await client.disconnect()
            except:
                pass  # Ignore errors during cleanup
            print("Cleanup complete.")


async def run_music_mode(mac_address: str = None):
    """
    Run music reactive mode.
    
    Args:
        mac_address: BLE device MAC address (uses config default if None)
    """
    music_mode = MusicMode(mac_address)
    await music_mode.run()


def run_music_mode_sync(mac_address: str = None):
    """Run music mode (synchronous wrapper)."""
    asyncio.run(run_music_mode(mac_address))
