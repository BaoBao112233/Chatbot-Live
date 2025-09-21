"""
Audio capture module using sounddevice.

Captures system audio loopback. On Linux/macOS, requires a virtual audio device
(such as PulseAudio loopback or Soundflower). On Windows, uses WASAPI loopback.

Streams audio chunks to ASR module.
"""

import sounddevice as sd
import numpy as np
import queue
import threading
import time
from datetime import datetime
from typing import Optional


class AudioCapture:
    def __init__(self, output_queue, shutdown_flag, sample_rate: int = 16000, chunk_size: int = 4096):
        """
        Initialize audio capture.

        Args:
            output_queue (queue.Queue): Queue to send audio chunks to ASR module.
            shutdown_flag (threading.Event): Event to signal graceful shutdown.
            sample_rate (int): Audio sample rate (default: 16000 Hz for VOSK).
            chunk_size (int): Number of samples per chunk (default: 4096).
        """
        self.output_queue = output_queue
        self.shutdown_flag = shutdown_flag
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.stream = None

        # Determine default input device
        self.device = self._find_loopback_device()
        if self.device is None:
            print("[AudioCapture] Warning: No loopback device found. Check OS setup.")
            print("   Linux/macOS: Use PulseAudio loopback or Soundflower.")
            print("   Windows: WASAPI loopback should be available.")
            print("   Falling back to default mic (may not capture system audio).")
            self.device = sd.default.device[0]  # Input device

    def _find_loopback_device(self) -> Optional[int]:
        """
        Try to find a loopback device.
        
        On Windows: Device name contains "loopback" or "stereo mix"
        On Linux: "pulse" or "alsa" devices with "monitor" in name
        On macOS: "Soundflower" or "BlackHole"
        """
        devices = sd.query_devices()
        hostapi = sd.query_hostapis()
        
        # Check by device name
        for i, device in enumerate(devices):
            name = device['name'].lower()
            if "loopback" in name or "stereo mix" in name:
                return i
            
            # Linux PulseAudio monitor
            if "monitor" in name and any(h['name'].lower() == "pulseaudio" for h in hostapi):
                return i
            
            # macOS
            if "soundflower" in name or "blackhole" in name:
                return i
        
        return None

    def callback(self, indata, frames, time, status):
        """
        Callback for audio stream.
        """
        if status:
            print(f"[AudioCapture] Stream status: {status}")
        
        # Convert to numpy array and put in queue
        audio_chunk = indata.copy().flatten().astype(np.float32)
        
        if not self.output_queue.full():
            self.output_queue.put({
                'audio': audio_chunk,
                'timestamp': time.inputBufferAdcTime,
                'sample_rate': self.sample_rate
            })
        else:
            print("[AudioCapture] ASR queue full, skipping audio chunk.")

    def run(self):
        """
        Start audio capture stream.
        """
        print(f"[AudioCapture] Starting audio capture on device {self.device}...")
        
        try:
            with sd.InputStream(
                device=self.device,
                channels=1,
                samplerate=self.sample_rate,
                blocksize=self.chunk_size,
                dtype='float32',
                callback=self.callback
            ) as self.stream:
                while not self.shutdown_flag.is_set():
                    time.sleep(0.1)
        except Exception as e:
            print(f"[AudioCapture] Error starting audio stream: {e}")
        
        print("[AudioCapture] Stopped.")