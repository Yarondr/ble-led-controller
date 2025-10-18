"""
Audio processing for LED control.

Handles audio stream processing, RMS calculation, and brightness mapping.
"""

import numpy as np
import pyaudio
import threading
import queue
import time
from .. import config


class AudioProcessor:
    """Audio processor for LED control with brightness smoothing."""
    
    def __init__(self):
        self.p = None
        self.stream = None
        self.brightness_history = []
        self.is_running = False
        self.stop_event = threading.Event()
        self.audio_queue = queue.Queue(maxsize=10)
        self.audio_thread = None
    
    def rms_to_brightness_hex(self, rms_value: float, max_rms: int) -> str:
        """
        Maps the audio RMS value to a brightness level and returns it as a two-digit hex string.
        Uses smoothing for smooth brightness changes.
        """
        # Calculate raw brightness (0-255 range)
        normalized_rms = np.clip(rms_value / max_rms, 0.0, 1.0)
        raw_brightness = config.MIN_BRIGHTNESS_VAL + int((255 - config.MIN_BRIGHTNESS_VAL) * normalized_rms)
        
        # Scale to configurable maximum instead of clipping
        # Scale from [MIN_BRIGHTNESS_VAL, 255] to [MIN_BRIGHTNESS_VAL, MAX_BRIGHTNESS_VAL]
        max_available_range = 255 - config.MIN_BRIGHTNESS_VAL
        target_max = config.MAX_BRIGHTNESS_VAL
        target_range = target_max - config.MIN_BRIGHTNESS_VAL
        
        # Scale the brightness proportionally
        scaled_brightness = config.MIN_BRIGHTNESS_VAL + int((raw_brightness - config.MIN_BRIGHTNESS_VAL) * (target_range / max_available_range))
        scaled_brightness = np.clip(scaled_brightness, config.MIN_BRIGHTNESS_VAL, target_max)
        
        # Add to smoothing history
        self.brightness_history.append(scaled_brightness)
        if len(self.brightness_history) > config.BRIGHTNESS_SMOOTHING_SAMPLES:
            self.brightness_history.pop(0)
        
        # Calculate smoothed brightness
        smoothed_brightness = int(np.mean(self.brightness_history))
        
        # Limit extreme brightness changes (similar to MAX_HUE_CHANGE)
        if len(self.brightness_history) > 1:
            previous_brightness = self.brightness_history[-2]
            brightness_change = smoothed_brightness - previous_brightness
            
            # Only limit if change is extreme
            if abs(brightness_change) > config.MAX_BRIGHTNESS_CHANGE:
                if config.DEBUG_LOGGING:
                    print('DEBUG: Limiting brightness change')
                if brightness_change > 0:
                    smoothed_brightness = previous_brightness + config.MAX_BRIGHTNESS_CHANGE
                else:
                    smoothed_brightness = previous_brightness - config.MAX_BRIGHTNESS_CHANGE
        
        smoothed_brightness = np.clip(smoothed_brightness, config.MIN_BRIGHTNESS_VAL, target_max)
        
        return f"{int(smoothed_brightness):02x}"
    
    def _audio_processing_thread(self):
        """Runs in a separate thread to avoid blocking the event loop."""
        try:
            while not self.stop_event.is_set():
                # Read audio data (blocking call, but in separate thread)
                try:
                    data = self.stream.read(config.CHUNK, exception_on_overflow=False)
                except IOError:
                    continue
                
                audio_data = np.frombuffer(data, dtype=np.int16)
                
                # Check for valid audio data
                if len(audio_data) == 0:
                    continue
                    
                # Calculate RMS with NaN protection
                audio_squared = audio_data.astype(np.float64) ** 2
                mean_squared = np.mean(audio_squared)
                
                # Handle NaN or invalid values
                if np.isnan(mean_squared) or mean_squared < 0:
                    rms = 0.0
                else:
                    rms = np.sqrt(mean_squared)
                
                # Process audio and get brightness
                brightness_hex = self.rms_to_brightness_hex(rms, config.MAX_RMS)
                
                # Put processed data in queue for BLE thread
                try:
                    self.audio_queue.put_nowait((rms, brightness_hex))
                except queue.Full:
                    pass  # Skip if queue is full
                    
        except Exception as e:
            print(f"Audio processing error: {e}")
        finally:
            print("Stopping audio stream...")
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()
            if self.p:
                self.p.terminate()
    
    def start(self):
        """Start audio processing."""
        if self.is_running:
            return
        
        self.p = pyaudio.PyAudio()
        self.stream = self.p.open(
            format=config.FORMAT, 
            channels=config.CHANNELS, 
            rate=config.RATE, 
            input=True,
            frames_per_buffer=config.CHUNK, 
            input_device_index=config.INPUT_DEVICE_INDEX
        )
        print("Listening to audio via Virtual Cable...")
        
        self.is_running = True
        self.stop_event.clear()
        self.audio_thread = threading.Thread(target=self._audio_processing_thread)
        self.audio_thread.start()
    
    def stop(self):
        """Stop audio processing."""
        if not self.is_running:
            return
        
        self.is_running = False
        self.stop_event.set()
        
        if self.audio_thread:
            self.audio_thread.join()
    
    def get_audio_data(self):
        """
        Get processed audio data from the queue.
        
        Returns:
            Tuple of (rms, brightness_hex) or None if no data available
        """
        try:
            return self.audio_queue.get_nowait()
        except queue.Empty:
            return None
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
