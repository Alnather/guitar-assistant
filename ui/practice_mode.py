# ui/practice_mode.py

from PySide6.QtWidgets import (
    QGroupBox, QVBoxLayout, QHBoxLayout, QLabel, QRadioButton,
    QButtonGroup, QComboBox, QSpinBox, QPushButton, QProgressBar
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QIcon
import random

class PracticeMode:
    def __init__(self, parent, video_player, session_manager, show_notification):
        self.parent = parent
        self.video_player = video_player
        self.session_manager = session_manager
        self.show_notification = show_notification  # Function to display notifications

        # Practice Mode Attributes
        self.practice_active = False
        self.practice_mode = "Fixed"  # or "Progressive"
        self.practice_speeds = []
        self.practice_times = []
        self.current_loop = 0
        self.current_speed_index = 0
        self.practice_marker = None
        self.original_volume = 100  # Default volume

        self.setup_practice_mode_ui()

    def setup_practice_mode_ui(self):
        # Create a GroupBox for Practice Mode
        self.practice_group = QGroupBox("Practice Mode")
        self.practice_layout_main = QVBoxLayout()
        self.practice_group.setLayout(self.practice_layout_main)

        # First Row: Mode Selection (Fixed or Progressive)
        mode_layout = QHBoxLayout()
        self.mode_fixed = QRadioButton("Fixed")
        self.mode_fixed.setChecked(True)
        self.mode_progressive = QRadioButton("Progressive")
        self.mode_group = QButtonGroup()
        self.mode_group.addButton(self.mode_fixed)
        self.mode_group.addButton(self.mode_progressive)
        mode_layout.addWidget(QLabel("Mode:"))
        mode_layout.addWidget(self.mode_fixed)
        mode_layout.addWidget(self.mode_progressive)
        self.practice_layout_main.addLayout(mode_layout)

        # Second Row: Options
        options_layout = QHBoxLayout()

        # Loop Speed
        self.loop_speed_label = QLabel("Loop Speed:")
        self.loop_speed_fixed = QComboBox()
        self.loop_speed_fixed.addItems(["0.5x", "0.75x","0.85x", "1x"])  # Fixed mode has only one speed
        self.loop_speed_progressive = QComboBox()
        self.loop_speed_progressive.addItems(["0.5x", "0.75x","0.85x", "1x"])
        self.loop_speed_progressive_second = QComboBox()
        self.loop_speed_progressive_second.addItems(["0.5x", "0.75x","0.85x", "1x"])
        self.loop_speed_layout = QVBoxLayout()
        self.loop_speed_layout.addWidget(self.loop_speed_fixed)
        self.loop_speed_layout.addWidget(self.loop_speed_progressive)
        self.loop_speed_layout.addWidget(self.loop_speed_progressive_second)
        self.loop_speed_progressive.hide()  # Initially hide progressive options
        self.loop_speed_progressive_second.hide()  # Initially hide progressive options
        options_layout.addWidget(self.loop_speed_label)
        options_layout.addLayout(self.loop_speed_layout)

        # Loop Times
        self.loop_times_label = QLabel("Loop Times:")
        self.loop_times_fixed = QSpinBox()
        self.loop_times_fixed.setRange(1, 100)
        self.loop_times_fixed.setValue(3)
        self.loop_times_progressive = QSpinBox()
        self.loop_times_progressive.setRange(1, 100)
        self.loop_times_progressive.setValue(3)
        self.loop_times_progressive_second = QSpinBox()
        self.loop_times_progressive_second.setRange(1, 100)
        self.loop_times_progressive_second.setValue(3)
        self.loop_times_layout = QVBoxLayout()
        self.loop_times_layout.addWidget(self.loop_times_fixed)
        self.loop_times_layout.addWidget(self.loop_times_progressive)
        self.loop_times_layout.addWidget(self.loop_times_progressive_second)
        self.loop_times_progressive.hide()  # Initially hide progressive options
        self.loop_times_progressive_second.hide()  # Initially hide progressive options
        options_layout.addWidget(self.loop_times_label)
        options_layout.addLayout(self.loop_times_layout)

        self.practice_layout_main.addLayout(options_layout)

        # Start Practice Button
        self.start_practice_button = QPushButton("Start Practice")
        self.start_practice_button.clicked.connect(self.start_practice_mode)
        self.practice_layout_main.addWidget(self.start_practice_button)

        # Progress Bar
        self.practice_progress = QProgressBar()
        self.practice_progress.setValue(0)
        self.practice_layout_main.addWidget(self.practice_progress)

        # Connect mode change signals
        self.mode_fixed.toggled.connect(self.update_practice_mode_ui)
        self.mode_progressive.toggled.connect(self.update_practice_mode_ui)

    def update_practice_mode_ui(self):
        if self.mode_fixed.isChecked():
            self.loop_speed_fixed.show()
            self.loop_speed_progressive.hide()
            self.loop_speed_progressive_second.hide()
            self.loop_times_fixed.show()
            self.loop_times_progressive.hide()
            self.loop_times_progressive_second.hide()
            
        elif self.mode_progressive.isChecked():
            self.loop_speed_fixed.hide()
            self.loop_speed_progressive.show()
            self.loop_speed_progressive_second.show()
            self.loop_times_fixed.hide()
            self.loop_times_progressive.show()
            self.loop_times_progressive_second.show()

    def start_practice_mode(self):
        if self.practice_active:
            # Stop the practice mode
            self.end_practice_mode()
            
            return

        if not self.parent.current_session:
            self.show_notification("Please load a session first.", "warning")
            return

        if not self.video_player.markers:
            self.show_notification("No markers available for practice.", "warning")
            return

        # Get the selected marker
        self.practice_marker = self.parent.selected_marker

        if not self.practice_marker:
            self.show_notification("Please select a marker to practice.", "warning")
            return
        
        # Change button to stop practice
        self.start_practice_button.setText("Stop Practice")

        # Prepare practice settings based on mode
        if self.mode_fixed.isChecked():
            self.practice_mode = "Fixed"
            speed = float(self.loop_speed_fixed.currentText().replace('x', ''))
            self.practice_speeds = [speed]
            self.practice_times = [self.loop_times_fixed.value()]
        else:
            self.practice_mode = "Progressive"
            # Get both speed options
            speed1 = float(self.loop_speed_progressive.currentText().replace('x', ''))
            speed2 = float(self.loop_speed_progressive_second.currentText().replace('x', ''))
            self.practice_speeds = [speed1, speed2]
            self.practice_times = [self.loop_times_progressive.value(), self.loop_times_progressive_second.value()]
        # Reset counters
        self.current_loop = 0
        self.current_speed_index = 0

        # Update progress bar
        total_loops = sum(self.practice_times)
        self.practice_progress.setMaximum(total_loops)
        self.practice_progress.setValue(0)

        self.practice_active = True
        self.show_notification("Practice mode started.", "success")

        # Shrink markers and notes sections
        self.parent.markers_list.setMaximumHeight(150)
        self.parent.notes_list.setMaximumHeight(150)
        
        # Start the first loop
        self.start_next_loop()


    def start_next_loop(self):
        if self.current_speed_index >= len(self.practice_speeds):
            self.end_practice_mode()
            return

        current_speed = self.practice_speeds[self.current_speed_index]
        
        loops_remaining = self.practice_times[self.current_speed_index]

        self.show_notification(f"Starting loop {self.current_loop + 1} at {current_speed}x speed.", "info")
        
        if loops_remaining <= 0:
            self.current_speed_index += 1
            self.start_next_loop()
            return

        # Set playback speed
        self.video_player.player.set_rate(current_speed)
        self.video_player.playback_button.setText(f"{current_speed}x")

        # Calculate loop start time (1 second before marker)
        loop_start = self.practice_marker.start_time - 1
        if loop_start < 0:
            loop_start = 0

        # Seek to loop start
        self.video_player.set_time(loop_start)

        # Fade in volume
        self.video_player.fade_in_volume(loop_start)

        # Start playing
        self.video_player.play()

        # Set a timer for loop duration
        loop_duration = self.practice_marker.end_time - loop_start
        self.loop_timer = QTimer(self.parent)
        self.loop_timer.setSingleShot(True)
        self.loop_timer.timeout.connect(self.finish_current_loop)
        self.loop_timer.start(loop_duration * 1000)  # Convert to milliseconds

    def finish_current_loop(self):
        if not self.practice_active:
            print("Practice mode stopped.")
            return
        # Pause the video
        self.video_player.play_pause()

        # Update counters
        self.current_loop += 1
        self.practice_progress.setValue(self.current_loop)
        self.practice_times[self.current_speed_index] -= 1

        # Proceed to next loop or speed
        try:
            self.start_next_loop()
        except IndexError:
            self.end_practice_mode()

    def end_practice_mode(self):
        self.practice_active = False
        self.current_speed_index = 0
        self.current_loop = 0
        self.practice_speeds = []
        self.practice_times = []
        self.practice_marker = None

        # Reset playback speed to normal
        self.video_player.player.set_rate(1.0)
        self.video_player.playback_button.setText("1x")

        # Reset progress bar
        self.practice_progress.setValue(0)

        # Restore markers and notes sections height
        self.parent.markers_list.setMaximumHeight(300)  # Adjust as per original size
        self.parent.notes_list.setMaximumHeight(300)    # Adjust as per original size

        self.show_notification("Practice mode completed.", "success")
        self.start_practice_button.setText("Start Practice")
