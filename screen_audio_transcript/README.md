# Screen & Audio Transcript Application

A real-time desktop application that captures screen content and system audio, converts them to text using OCR and ASR, and outputs a merged live transcript.

## Features

- ✅ Full-screen screen capture at configurable FPS (2–5)
- ✅ Frame difference detection to avoid redundant OCR
- ✅ System audio loopback capture (Windows, macOS, Linux)
- ✅ Offline speech recognition with VOSK (no API keys needed)
- ✅ Real-time OCR and ASR with streaming output
- ✅ Threaded architecture for low latency
- ✅ Console output with timestamps
- ✅ WebSocket output endpoint (planned)

## Installation

### 1. Install Python dependencies

```bash
pip install mss pillow opencv-python pytesseract sounddevice vosk
```

### 2. Install Tesseract OCR (OS-specific)

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install tesseract-ocr
sudo apt install libtesseract-dev
```

#### macOS
```bash
brew install tesseract
```

#### Windows
Download the installer from: https://github.com/UB-Mannheim/tesseract/wiki

After installation, ensure `tesseract` is in your PATH. You can test with:
```cmd
tesseract --version
```

### 3. Download VOSK Model

Download the small English model:

🔗 https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip

Extract and place the folder `vosk-model-small-en-us-0.15` in the project root:

```
/screen_audio_transcript
    /vosk-model-small-en-us-0.15   ← Extract here
    main.py
    ...
```

## Audio Setup (OS-Specific)

### Linux (PulseAudio)

Enable loopback to capture system audio:

```bash
# Load loopback module
pactl load-module module-null-sink sink_name=VirtualMic
pactl load-module module-remap-source source_name=VirtualMic_Mono master=VirtualMic.monitor channels=1 channel_map=mono

# Set VirtualMic_Mono as default input in PulseAudio Volume Control (pavucontrol)
# Then go to "Recording" tab and set your app to record from "Monitor of VirtualMic"
```

### macOS

Install [BlackHole](https://github.com/ExistentialAudio/BlackHole) (2ch or 16ch) or [Soundflower](https://github.com/Ferdi265/soundflower):

- Install BlackHole
- Set BlackHole as output in System Settings → Sound → Output
- Set BlackHole as input in System Settings → Sound → Input

### Windows

Enable "Stereo Mix":

1. Right-click speaker icon → "Sounds"
2. Go to "Recording" tab
3. Right-click → "Show Disabled Devices"
4. Enable "Stereo Mix" (if available)
5. Set it as default device

> Note: Some audio drivers (especially Realtek) hide Stereo Mix. Update drivers or use VB-Audio Cable if needed.

## Usage

Run the application:

```bash
python main.py
```

You should see real-time output like:

```
[2025-09-21T10:30:25.123456] [OCR] The quick brown fox jumps over the lazy dog.
[2025-09-21T10:30:26.789012] [ASR] Hello, this is a test of the speech recognition system.
```

Press `Ctrl+C` to stop gracefully.

## Performance Tips

- Reduce FPS in `ScreenCapture` if CPU usage is high.
- Use a smaller OCR region if you only care about a portion of the screen.
- Use the small VOSK model (`small-en-us`) for lower memory use.
- Increase queue sizes if you experience dropped frames, but monitor memory.

## Future Improvements

- Add WebSocket server using `websockets` or `FastAPI` for real-time streaming to browser
- Add GUI with PyQt or Tkinter
- Add text-to-speech feedback
- Save transcripts to file

## License

MIT
