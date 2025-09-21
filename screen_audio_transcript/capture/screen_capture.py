"""
Screen capture module using mss.

Captures full screen at configurable FPS, applies preprocessing (resize, grayscale),
and detects frame differences to avoid redundant OCR.
"""

import mss
import mss.tools
import numpy as np
import cv2
import time
import threading
from datetime import datetime
from typing import Optional


class ScreenCapture:
    def __init__(self, output_queue, shutdown_flag, fps: int = 3):
        """
        Initialize screen capture.

        Args:
            output_queue (queue.Queue): Queue to send captured frames to OCR module.
            shutdown_flag (threading.Event): Event to signal graceful shutdown.
            fps (int): Frames per second for screen capture (default: 3).
        """
        self.output_queue = output_queue
        self.shutdown_flag = shutdown_flag
        self.fps = fps
        self.interval = 1.0 / fps
        self.last_frame = None  # For difference detection
        self.sct = None  # Initialize in run() to avoid threading issues
        self.monitor = None

    def preprocess(self, frame: np.ndarray) -> np.ndarray:
        """
        Preprocess frame: resize and convert to grayscale.
        
        Reduces computational load for OCR.
        """
        # Resize to 1/4 size (adjust as needed)
        h, w = frame.shape[:2]
        new_w, new_h = w // 4, h // 4
        resized = cv2.resize(frame, (new_w, new_h))
        
        # Convert to grayscale
        gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
        
        return gray

    def frame_diff(self, current: np.ndarray, previous: Optional[np.ndarray]) -> bool:
        """
        Detect if frame has changed significantly (to avoid redundant OCR).
        
        Returns True if significant change detected.
        """
        if previous is None:
            return True
        
        # Compute absolute difference
        diff = cv2.absdiff(current, previous)
        
        # Threshold to binary
        _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)
        
        # Count non-zero pixels
        non_zero = np.count_nonzero(thresh)
        
        # If more than 1% of pixels changed, consider it significant
        return non_zero > (thresh.size * 0.01)

    def run(self):
        """
        Main capture loop.
        """
        print("[ScreenCapture] Starting screen capture...")
        
        # Initialize mss in the thread to avoid threading issues
        self.sct = mss.mss()
        self.monitor = self.sct.monitors[1]  # Primary monitor
        
        while not self.shutdown_flag.is_set():
            start_time = time.time()
            
            try:
                # Capture screen
                screenshot = self.sct.grab(self.monitor)
                frame = np.array(screenshot)
                
                # Preprocess
                processed_frame = self.preprocess(frame)
                
                # Check for frame difference
                if self.frame_diff(processed_frame, self.last_frame):
                    # Put frame in queue for OCR
                    if not self.output_queue.full():
                        self.output_queue.put({
                            'frame': processed_frame,
                            'timestamp': datetime.now().isoformat()
                        })
                    else:
                        print("[ScreenCapture] OCR queue full, skipping frame.")
                    
                    self.last_frame = processed_frame
                else:
                    # Skip OCR if no significant change
                    pass
                
                # Sleep to maintain FPS
                elapsed = time.time() - start_time
                sleep_time = self.interval - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)
                
            except Exception as e:
                print(f"[ScreenCapture] Error capturing screen: {e}")
                time.sleep(1)  # Avoid tight loop on error

        # Clean up
        if self.sct:
            self.sct.close()
        print("[ScreenCapture] Stopped.")