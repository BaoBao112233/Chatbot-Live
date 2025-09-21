"""
Output module: prints transcript to console and serves via WebSocket.

Currently only prints to console. WebSocket server can be added later.
"""

import queue
import threading
import time
from datetime import datetime
import json


class TranscriptOutput:
    def __init__(self, input_queue, shutdown_flag):
        """
        Initialize output module.

        Args:
            input_queue (queue.Queue): Queue to receive transcript items.
            shutdown_flag (threading.Event): Event to signal graceful shutdown.
        """
        self.input_queue = input_queue
        self.shutdown_flag = shutdown_flag

    def run(self):
        """
        Main output loop: prints transcripts to console.
        """
        print("[TranscriptOutput] Starting output stream...")
        
        while not self.shutdown_flag.is_set():
            try:
                item = self.input_queue.get(timeout=1)
                
                # Format output
                timestamp = item['timestamp']
                text_type = item['type'].upper()
                text = item['text']
                
                # Print to console
                print(f"[{timestamp}] [{text_type}] {text}")
                
                # Optional: Write to file or send via WebSocket here
                # For now: console only
                
                self.input_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[TranscriptOutput] Error in output: {e}")
                continue

        print("[TranscriptOutput] Stopped.")
