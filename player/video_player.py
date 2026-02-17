# player/video_player.py

import sys
import vlc
import pafy
from yt_dlp import YoutubeDL
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, QMessageBox, QMenu, QInputDialog, QHBoxLayout
)
from PySide6.QtCore import Qt, QTimer, Signal, QSize
from PySide6.QtGui import QPainter, QColor, QPen, QIcon
import os
from ui.components import ClickableSlider

class Marker:
    def __init__(self, name, start_time, end_time, color, notes=None):
        self.name = name
        self.start_time = start_time  # in seconds
        self.end_time = end_time      # in seconds
        self.color = color            # e.g., "red", "green", etc.
        self.notes = notes if notes else []  # List to store notes

    def to_dict(self):
        return {
            "name": self.name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "color": self.color,
            "notes": self.notes
        }

class VideoPlayer(QWidget):
    marker_added = Signal(Marker)  # Signal emits when a marker is added

    def __init__(self, parent=None):
        super(VideoPlayer, self).__init__(parent)

        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()

        self.is_paused = False
        self.markers = []  # List to store markers
        self.muted = False

        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout()

        # Video Frame Placeholder
        self.video_frame = QWidget(self)
        self.video_frame.setStyleSheet("background-color: black;")
        self.layout.addWidget(self.video_frame, stretch=1)

        # Playback Controls
        controls_layout = QHBoxLayout()

        # Play/Pause Button with Icon
        self.play_button = QPushButton()
        self.play_button.setIcon(QIcon.fromTheme("media-playback-start"))
        self.play_button.setIconSize(QSize(24, 24))
        self.play_button.clicked.connect(self.play_pause)
        controls_layout.addWidget(self.play_button)

        # Mute Button
        self.mute_button = QPushButton()
        self.mute_button.setIcon(QIcon.fromTheme("audio-volume-muted"))
        self.mute_button.setIconSize(QSize(24, 24))
        self.mute_button.clicked.connect(self.toggle_mute)
        controls_layout.addWidget(self.mute_button)

        # Playback Speed Button
        self.playback_button = QPushButton("1x")
        self.playback_button.setIcon(QIcon.fromTheme("media-playback-rate"))
        self.playback_button.setIconSize(QSize(24, 24))
        self.playback_button.setMenu(self.create_playback_menu())
        controls_layout.addWidget(self.playback_button)

        # Seek Slider
        self.position_slider = ClickableSlider(Qt.Horizontal)
        self.position_slider.setRange(0, 1000)
        self.position_slider.sliderMoved.connect(self.set_position)
        self.position_slider.clicked_at.connect(self.set_position_from_click)
        controls_layout.addWidget(self.position_slider, stretch=1)

        # Time Label
        self.time_label = QLabel("00:00 / 00:00")
        controls_layout.addWidget(self.time_label)

        self.layout.addLayout(controls_layout)

        self.setLayout(self.layout)

        # Timer to update UI
        self.timer = QTimer(self)
        self.timer.setInterval(1000)  # Update every second
        self.timer.timeout.connect(self.update_ui)
        self.timer.start()

    def create_playback_menu(self):
        menu = QMenu(self)
        speeds = [0.5, 0.75, 1.0, 'Custom']
        for speed in speeds:
            action = menu.addAction(f"{speed}x")
            if speed == 'Custom':
                action.triggered.connect(self.set_custom_speed)
            else:
                action.triggered.connect(lambda checked, s=speed: self.set_playback_speed(s))
        return menu

    def set_playback_speed(self, speed):
        self.player.set_rate(speed)
        self.playback_button.setText(f"{speed}x")

    def set_custom_speed(self):
        speed, ok = QInputDialog.getDouble(self, "Custom Playback Speed", "Enter playback speed:", decimals=2, min=0.1, max=4.0)
        if ok:
            self.player.set_rate(speed)
            self.playback_button.setText(f"{speed}x")

    def toggle_mute(self):
        self.muted = not self.muted
        self.player.audio_set_mute(self.muted)
        if self.muted:
            self.mute_button.setIcon(QIcon.fromTheme("audio-volume-muted"))
        else:
            self.mute_button.setIcon(QIcon.fromTheme("audio-volume-high"))

    def get_youtube_video_url(self, youtube_url):
        ydl_opts = {
            'format': 'best',
        }
        with YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(youtube_url, download=False)
            video_url = info_dict.get('url', None)
            return video_url

    def load_video(self, video_path):
        youtube_video=False
        if not os.path.isfile(video_path):
            # Check if youtube is in the url
            if "youtube" in video_path:
                youtube_video=True
            else:
                QMessageBox.critical(self, "Error", f"File not found: {video_path}")
                return
        
        if youtube_video:
            video_path = self.get_youtube_video_url(video_path)
            if not video_path:
                QMessageBox.critical(self, "Error", "Failed to get YouTube video URL.")
                return
        self.media = self.instance.media_new(video_path)
        self.player.set_media(self.media)

        if sys.platform.startswith('linux'):  # for Linux using the X Server
            self.player.set_xwindow(int(self.video_frame.winId()))
        elif sys.platform == "win32":  # for Windows
            self.player.set_hwnd(int(self.video_frame.winId()))
        elif sys.platform == "darwin":  # for MacOS
            self.player.set_nsobject(int(self.video_frame.winId()))

        self.play()

    def play_pause(self):
        if self.player.is_playing():
            self.player.pause()
            self.play_button.setIcon(QIcon.fromTheme("media-playback-start"))
            self.is_paused = True
        else:
            self.player.play()
            self.play_button.setIcon(QIcon.fromTheme("media-playback-pause"))
            self.is_paused = False

    def play(self):
        self.player.play()
        self.play_button.setIcon(QIcon.fromTheme("media-playback-pause"))

    def set_position(self, position):
        self.player.set_position(position / 1000.0)

    def set_position_from_click(self, position):
        self.player.set_position(position)
        self.position_slider.setValue(int(position * 1000))

    def set_time(self, seconds):
        """
        Seek to a specific time in seconds.
        """
        self.player.set_time(seconds * 1000)

    def update_ui(self):
        # Update the slider position and time label
        if self.player.is_playing():
            # Set slider to the desired position
            pos = self.player.get_position() * 1000
            self.position_slider.setValue(int(pos))

            # Update time label
            current_time = self.player.get_time() // 1000  # in seconds
            total_time = self.player.get_length() // 1000  # in seconds
            self.time_label.setText(f"{self.format_time(current_time)} / {self.format_time(total_time)}")

    def format_time(self, seconds):
        if seconds < 0:
            seconds = 0
        mins = seconds // 60
        secs = seconds % 60
        return f"{int(mins):02d}:{int(secs):02d}"

    def add_marker(self, marker):
        self.markers.append(marker)
        self.marker_added.emit(marker)
        # Add markers to the slider
        video_length = self.player.get_length() / 1000.0  # in seconds
        if video_length > 0:
            # Calculate relative positions for start and end markers
            start_position = marker.start_time / video_length
            end_position = marker.end_time / video_length

            # Check proximity: if start is too close to any existing end marker, skip adding start marker
            proximity_threshold = 5  # seconds
            too_close = False
            for existing_marker in self.markers[:-1]:  # exclude the current marker
                if abs(existing_marker.end_time - marker.start_time) <= proximity_threshold:
                    too_close = True
                    break

            if not too_close:
                self.position_slider.add_marker(start_position, marker.color)
            # Always add end marker
            self.position_slider.add_marker(end_position, marker.color)

    def fade_in_volume(self, loop_start_time):
        """
        Gradually increase the volume from 0 to the original volume over 1 second.
        """
        self.original_volume = self.player.audio_get_volume()
        self.player.audio_set_volume(0)

        self.fade_timer = QTimer(self)
        self.fade_timer.setInterval(100)  # 100 ms intervals
        self.fade_timer.timeout.connect(self.increment_volume)
        self.fade_steps = 10  # Number of steps to reach original volume
        self.current_fade_step = 0
        self.fade_timer.start()

    def increment_volume(self):
        if self.current_fade_step < self.fade_steps:
            new_volume = int((self.original_volume / self.fade_steps) * (self.current_fade_step + 1))
            self.player.audio_set_volume(new_volume)
            self.current_fade_step += 1
        else:
            self.fade_timer.stop()
            self.player.audio_set_volume(self.original_volume)
