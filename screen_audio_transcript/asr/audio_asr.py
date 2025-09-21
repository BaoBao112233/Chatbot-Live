"""
ASR module using VOSK for offline speech recognition.

Streams audio chunks to VOSK for real-time transcription.
"""

import queue
import threading
import vosk
import numpy as np
import json
from datetime import datetime


class AudioASR:
    def __init__(self, input_queue, output_queue, shutdown_flag, model_path: str = "./vosk-model-small-en-us-0.15"):
        """
        Initialize ASR module.

        Args:
            input_queue (queue.Queue): Queue to receive audio chunks.
            output_queue (queue.Queue): Queue to send ASR results to merger.
            shutdown_flag (threading.Event): Event to signal graceful shutdown.
            model_path (str): Path to VOSK model directory (must be downloaded).
        """
        self.input_queue = input_queue
        self.output_queue = output_queue
        self.shutdown_flag = shutdown_flag
        self.model_path = model_path

        # Load VOSK model
        try:
            self.model = vosk.Model(model_path)
            self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
            print(f"[AudioASR] Loaded VOSK model from {model_path}")
        except Exception as e:
            print(f"[AudioASR] Error loading VOSK model: {e}")
            print("   Download model from: https://alphacephei.com/vosk/models")
            print("   Extract and place in ./vosk-model-small-en-us-0.15")
            self.model = None

    def run(self):
        """
        Main ASR loop.
        """
        if not self.model:
            print("[AudioASR] Model not loaded, skipping ASR.")
            return

        print("[AudioASR] Starting ASR...")
        
        while not self.shutdown_flag.is_set():
            try:
                item = self.input_queue.get(timeout=1)
                audio_chunk = item['audio']
                timestamp = item['timestamp']
                
                # Feed audio chunk to recognizer
                if self.recognizer.AcceptWaveform(audio_chunk.tobytes()):
                    result = self.recognizer.Result()
                    result_dict = json.loads(result)
                    text = result_dict.get('text', '').strip()
                    if text:
                        result = {
                            'type': 'asr',
                            'text': text,
                            'timestamp': timestamp
                        }
                        
                        if not self.output_queue.full():
                            self.output_queue.put(result)
                        else:
                            print("[AudioASR] Output queue full, skipping ASR result.")
                
                # Partial results (optional)
                partial_result = self.recognizer.PartialResult()
                partial_dict = json.loads(partial_result)
                partial_text = partial_dict.get('partial', '').strip()
                if partial_text and len(partial_text) > 2:  # Avoid noise
                    # Optional: send partials to output (can be filtered later)
                    pass
                
                self.input_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                print(f"[AudioASR] Error during ASR: {e}")
                continue

        print("[AudioASR] Stopped.")