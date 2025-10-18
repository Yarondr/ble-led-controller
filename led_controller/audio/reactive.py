"""
Audio reactive controller for LED color changes.

Handles intensity change detection and hue calculation based on audio input.
"""

import time
import numpy as np
from .. import config


class AudioReactiveController:
    """Simple audio-reactive controller that changes LEDs based on intensity changes."""
    
    def __init__(self):
        self.last_debug_time = 0
        self.frame_count = 0

    def calculate_intensity_change(self, current_rms, previous_rms):
        """Calculate how much the audio intensity has changed."""
        if previous_rms == 0:
            return 0.0
        
        # Calculate relative change (positive or negative)
        change_ratio = (current_rms - previous_rms) / previous_rms
        return change_ratio

    def get_hue_change_from_intensity(self, intensity_change):
        """Convert intensity change to hue change amount."""
        # Map intensity change to hue change
        # Stronger changes = bigger hue shifts
        hue_change = intensity_change * config.INTENSITY_CHANGE_SENSITIVITY
        
        # Limit the maximum change to prevent too dramatic shifts
        hue_change = np.clip(hue_change, -config.MAX_HUE_CHANGE, config.MAX_HUE_CHANGE)
        
        return hue_change

    def debug_output(self, current_rms, previous_rms, intensity_change, hue_change):
        """Debug output every 2 seconds."""
        current_time = time.time()
        if current_time - self.last_debug_time > 2.0:
            print(f"DEBUG: Audio Reactive - RMS: {current_rms:.1f}, Change: {intensity_change:.3f}, Hue Change: {hue_change:.3f}")
            self.last_debug_time = current_time
