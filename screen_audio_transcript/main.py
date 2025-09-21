"""
Main entry point for the Screen & Audio Transcript Application.

This application captures screen and system audio in real-time, performs OCR and ASR,
and merges the outputs into a single live transcript stream via console and WebSocket.
"""

import os
import sys
import time
import signal
import threading
import queue
from datetime import datetime

# Import modules
from capture.screen_capture import ScreenCapture
from capture.audio_capture import AudioCapture
from ocr.screen_ocr import ScreenOCR
from asr.audio_asr import AudioASR
from output.transcript_output import TranscriptOutput

# Global flag for graceful shutdown
shutdown_flag = threading.Event()


def signal_handler(signum, frame):
    print("\nReceived shutdown signal. Shutting down gracefully...")
    shutdown_flag.set()


def main():
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Initialize components
    screen_queue = queue.Queue(maxsize=5)  # Limit queue size to prevent memory overload
    audio_queue = queue.Queue(maxsize=5)
    output_queue = queue.Queue()

    screen_capture = ScreenCapture(screen_queue, shutdown_flag)
    audio_capture = AudioCapture(audio_queue, shutdown_flag)
    screen_ocr = ScreenOCR(screen_queue, output_queue, shutdown_flag)
    audio_asr = AudioASR(audio_queue, output_queue, shutdown_flag)
    transcript_output = TranscriptOutput(output_queue, shutdown_flag)

    # Start threads
    screen_capture_thread = threading.Thread(target=screen_capture.run, daemon=True)
    audio_capture_thread = threading.Thread(target=audio_capture.run, daemon=True)
    screen_ocr_thread = threading.Thread(target=screen_ocr.run, daemon=True)
    audio_asr_thread = threading.Thread(target=audio_asr.run, daemon=True)
    output_thread = threading.Thread(target=transcript_output.run, daemon=True)

    screen_capture_thread.start()
    audio_capture_thread.start()
    screen_ocr_thread.start()
    audio_asr_thread.start()
    output_thread.start()

    print("Screen & Audio Transcript Application started. Press Ctrl+C to exit.")

    # Keep main thread alive
    try:
        while not shutdown_flag.is_set():
            time.sleep(0.1)
    except KeyboardInterrupt:
        shutdown_flag.set()

    # Wait for all threads to finish
    screen_capture_thread.join()
    audio_capture_thread.join()
    screen_ocr_thread.join()
    audio_asr_thread.join()
    output_thread.join()

    print("Application shutdown complete.")


if __name__ == "__main__":
    main()