"""
OCR module using pytesseract.

Takes preprocessed screen frames and extracts text.
"""

import pytesseract
import numpy as np
import queue
import threading
from PIL import Image
from datetime import datetime


class ScreenOCR:
    def __init__(self, input_queue, output_queue, shutdown_flag):
        """
        Initialize OCR module.

        Args:
            input_queue (queue.Queue): Queue to receive screen frames.
            output_queue (queue.Queue): Queue to send OCR results to merger.
            shutdown_flag (threading.Event): Event to signal graceful shutdown.
        """
        self.input_queue = input_queue
        self.output_queue = output_queue
        self.shutdown_flag = shutdown_flag

        # Set Tesseract path if needed (Linux: usually /usr/bin/tesseract)
        # Uncomment and set if tesseract is not in PATH
        # pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'

    def run(self):
        """
        Main OCR loop.
        """
        print("[ScreenOCR] Starting OCR...")
        
        while not self.shutdown_flag.is_set():
            try:
                # Non-blocking get with timeout
                item = self.input_queue.get(timeout=1)
                frame = item['frame']
                timestamp = item['timestamp']
                
                # Convert numpy array to PIL Image
                img = Image.fromarray(frame)
                
                # Perform OCR
                text = pytesseract.image_to_string(img, lang='eng')
                
                # Clean up text
                text = text.strip()
                if text:
                    result = {
                        'type': 'ocr',
                        'text': text,
                        'timestamp': timestamp
                    }
                    
                    # Put in output queue
                    if not self.output_queue.full():
                        self.output_queue.put(result)
                    else:
                        print("[ScreenOCR] Output queue full, skipping OCR result.")
                
                self.input_queue.task_done()
                
            except queue.Empty:
                continue  # Keep looping
            except Exception as e:
                print(f"[ScreenOCR] Error during OCR: {e}")
                continue

        print("[ScreenOCR] Stopped.")