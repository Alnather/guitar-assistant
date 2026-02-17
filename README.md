# Guitar Assistant 🎸

A desktop application for guitarists to practice songs more effectively. Load YouTube videos or local video files, create markers for specific sections, and use practice mode to loop sections at different speeds.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PySide6](https://img.shields.io/badge/GUI-PySide6-green.svg)
![VLC](https://img.shields.io/badge/Video-VLC-orange.svg)

## Features

### 🎬 Video Player
- Load local video files (MP4, AVI, MKV, etc.)
- Stream directly from YouTube URLs
- Variable playback speed (0.5x, 0.75x, 1x, or custom)
- Scrub through video with progress slider
- Mute/unmute toggle

### 📍 Markers & Sections
- Create markers for specific sections of a song (verse, chorus, solo, etc.)
- Set start and end times with colored visual indicators
- Add notes to each marker for practice reminders
- Visual markers displayed on the video timeline

### 🔄 Practice Mode
- **Fixed Mode**: Loop a section at a consistent speed
- **Progressive Mode**: Gradually increase speed as you improve
- Configurable loop count for each speed level
- Visual progress bar to track practice sessions

### 💾 Session Management
- Save multiple practice sessions
- Each session stores video path and all markers
- Quickly switch between different songs you're learning

### 🎤 Voice Control (Experimental)
- Voice-activated commands using OpenAI API
- Hands-free control while practicing guitar

## Installation

### Prerequisites
- Python 3.8 or higher
- VLC media player installed on your system

### Setup

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/guitar-assistant.git
cd guitar-assistant
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. (Optional) For voice control, set environment variables:
```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_THREAD_ID="your-thread-id"
export OPENAI_ASSISTANT_ID="your-assistant-id"
```

## Usage

Run the application:
```bash
python main.py
```

### Quick Start
1. Click **Sessions** in the sidebar
2. Enter a session name and click **Create New Session**
3. Select a video file or paste a YouTube URL
4. Double-click on the session to load the video
5. Use the video player to find sections you want to practice
6. Create markers by clicking on the timeline
7. Switch to **Practice Mode** and select a marker to loop

### Keyboard Shortcuts
- `Space` - Play/Pause
- `←` / `→` - Seek backward/forward
- `↑` / `↓` - Volume up/down

## Project Structure

```
guitar_assistant/
├── main.py                 # Application entry point
├── audio/
│   └── voice_control.py    # Voice command handling
├── data/
│   └── sessions.json       # Saved sessions (gitignored)
├── managers/
│   └── session_manager.py  # Session persistence logic
├── models/
│   ├── marker.py           # Marker data model
│   └── session.py          # Session data model
├── player/
│   └── video_player.py     # VLC-based video player widget
├── ui/
│   ├── components.py       # Reusable UI components
│   ├── main_window.py      # Main application window
│   └── practice_mode.py    # Practice mode widget
└── utils/
    └── __init__.py
```

## Technologies Used

- **PySide6** - Qt for Python GUI framework
- **python-vlc** - VLC media player bindings
- **yt-dlp** - YouTube video extraction
- **fuzzywuzzy** - Fuzzy string matching for search
- **OpenAI API** - Voice command processing (optional)

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests

## License

This project is open source and available under the [MIT License](LICENSE).

## Acknowledgments

- VLC media player for the robust video playback engine
- Qt/PySide6 for the cross-platform GUI framework
