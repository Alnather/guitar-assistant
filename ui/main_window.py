# ui/main_window.py

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QListWidget, QFileDialog, QLabel, QMessageBox,
    QStackedLayout, QInputDialog
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QKeySequence, QShortcut, QIcon
from player.video_player import VideoPlayer
from managers.session_manager import SessionManager
from models.marker import Marker
from ui.practice_mode import PracticeMode
import random

# import fuzzy search
from fuzzywuzzy import fuzz

class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()

        self.setWindowTitle("Guitar Assistant")
        self.setGeometry(0, 100, 1600, 800)

        self.session_manager = SessionManager()
        
        self.current_session = None
        self.start_marker = None
        self.selected_marker = None

        # Initialize Status Bar for Notifications
        self.status_bar = self.statusBar()

        self.init_ui()
        self.init_shortcuts()

        # Timer to monitor marker transitions
        self.monitor_timer = QTimer()
        self.monitor_timer.setInterval(500)  # Check every 0.5 seconds
        self.monitor_timer.timeout.connect(self.monitor_marker_transition)
        self.monitor_timer.start()
        
        # for every marker, display_marker
            

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        self.main_layout = QHBoxLayout()  # Instance attribute
        central_widget.setLayout(self.main_layout)

        # Sidebar Container Layout
        sidebar_container = QVBoxLayout()
        sidebar_container.setAlignment(Qt.AlignTop)

        # Sidebar Toggle Button (Placed outside the sidebar to remain visible)
        self.sidebar_toggle_button = QPushButton(">")
        self.sidebar_toggle_button.setFixedWidth(30)
        self.sidebar_toggle_button.clicked.connect(self.toggle_sidebar)
        sidebar_container.addWidget(self.sidebar_toggle_button, alignment=Qt.AlignLeft)

        # Sidebar Layout
        self.sidebar_widget = QWidget()
        self.sidebar_layout = QVBoxLayout()
        self.sidebar_layout.setAlignment(Qt.AlignTop)
        self.sidebar_widget.setLayout(self.sidebar_layout)

        # Sessions Button
        self.sessions_button = QPushButton("Sessions")
        self.sessions_button.setIcon(QIcon.fromTheme("folder"))
        self.sessions_button.clicked.connect(self.show_sessions)
        self.sidebar_layout.addWidget(self.sessions_button)

        # Notes/Markers Button
        self.notes_button = QPushButton("Notes/Markers")
        self.notes_button.setIcon(QIcon.fromTheme("edit"))
        self.notes_button.clicked.connect(self.show_notes)
        self.sidebar_layout.addWidget(self.notes_button)

        # Practice Mode Button
        self.practice_button = QPushButton("Practice Mode")
        self.practice_button.setIcon(QIcon.fromTheme("media-playback-start"))
        self.practice_button.clicked.connect(self.show_practice)
        self.sidebar_layout.addWidget(self.practice_button)

        # Add sidebar to sidebar_container
        sidebar_container.addWidget(self.sidebar_widget)

        # Add sidebar_container to main_layout
        self.main_layout.addLayout(sidebar_container, stretch=1)

        # Video Player (Always Visible)
        self.video_player = VideoPlayer()
        self.video_player.marker_added.connect(self.display_marker)
        self.main_layout.addWidget(self.video_player, stretch=3)

        # Main Content Area with Sections
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout()
        self.content_widget.setLayout(self.content_layout)

        # Section Hide/Unhide Button
        self.section_toggle_button = QPushButton("<")
        self.section_toggle_button.setFixedWidth(30)
        self.section_toggle_button.clicked.connect(self.toggle_section)
        self.content_layout.addWidget(self.section_toggle_button, alignment=Qt.AlignRight)

        # Stacked Layout for different sections
        self.stacked_layout = QStackedLayout()

        # Sessions Section
        self.sessions_widget = QWidget()
        self.sessions_layout = QVBoxLayout()

        # Session Creation Layout
        session_creation_layout = QHBoxLayout()

        self.session_name_input = QLineEdit()
        self.session_name_input.setPlaceholderText("Enter session name (e.g., Godfather Theme)")
        session_creation_layout.addWidget(self.session_name_input)

        self.add_session_button = QPushButton("Create New Session")
        self.add_session_button.clicked.connect(self.create_session)
        session_creation_layout.addWidget(self.add_session_button)

        self.sessions_layout.addLayout(session_creation_layout)

        # Sessions List
        sessions_label = QLabel("Existing Sessions:")
        self.sessions_layout.addWidget(sessions_label)

        self.sessions_list = QListWidget()
        self.sessions_list.itemDoubleClicked.connect(self.load_session_video)
        self.sessions_layout.addWidget(self.sessions_list)

        self.sessions_widget.setLayout(self.sessions_layout)
        self.stacked_layout.addWidget(self.sessions_widget)

        # Notes/Markers Section
        self.notes_widget = QWidget()
        self.notes_layout = QVBoxLayout()

        # Markers Header
        markers_header_layout = QHBoxLayout()
        markers_header_layout.addWidget(QLabel("Markers"))
        self.notes_layout.addLayout(markers_header_layout)

        # Markers List
        self.markers_list = QListWidget()
        self.markers_list.itemClicked.connect(self.select_marker)
        self.notes_layout.addWidget(self.markers_list)

        # Notes Header
        notes_header_layout2 = QHBoxLayout()
        notes_header_layout2.addWidget(QLabel("Notes"))
        self.notes_layout.addLayout(notes_header_layout2)

        # Notes List
        self.notes_list = QListWidget()
        self.notes_layout.addWidget(self.notes_list)

        self.notes_widget.setLayout(self.notes_layout)
        self.stacked_layout.addWidget(self.notes_widget)

        # Practice Mode Section
        self.practice_widget = QWidget()
        self.practice_layout = QVBoxLayout()
        self.practice_layout.addWidget(QLabel("Practice Mode Section (Placeholder)"))
        self.practice_widget.setLayout(self.practice_layout)
        self.stacked_layout.addWidget(self.practice_widget)

        # Add stacked layout to content layout
        self.content_layout.addLayout(self.stacked_layout, stretch=1)

        # Add content widget to main layout
        self.main_layout.addWidget(self.content_widget, stretch=2)

        # Initialize Practice Mode
        self.practice_mode = PracticeMode(
            parent=self,
            video_player=self.video_player,
            session_manager=self.session_manager,
            show_notification=self.show_notification
        )
        self.content_layout.addWidget(self.practice_mode.practice_group)

        # Load existing sessions into the list
        self.load_sessions_into_list()

    def format_time(self, seconds):
        if seconds < 0:
            seconds = 0
        mins = seconds // 60
        secs = seconds % 60
        return f"{int(mins):02d}:{int(secs):02d}"

    def load_sessions_into_list(self):
        self.sessions_list.clear()
        for session in self.session_manager.get_sessions():
            self.sessions_list.addItem(f"{session.name}")

    def init_shortcuts(self):
        # Key bindings
        self.shortcut_z = QShortcut(QKeySequence("Z"), self)
        self.shortcut_z.activated.connect(self.assign_start_marker)

        self.shortcut_x = QShortcut(QKeySequence("X"), self)
        self.shortcut_x.activated.connect(self.assign_end_marker)

        self.shortcut_c = QShortcut(QKeySequence("C"), self)
        self.shortcut_c.activated.connect(self.add_note)

        self.shortcut_esc = QShortcut(QKeySequence("Escape"), self)
        self.shortcut_esc.activated.connect(self.unselect_marker)

        # Playback Controls
        self.shortcut_left = QShortcut(QKeySequence(Qt.Key_Left), self)
        self.shortcut_left.activated.connect(lambda: self.seek_backward())

        self.shortcut_shift_left = QShortcut(QKeySequence("Shift+Left"), self)
        self.shortcut_shift_left.activated.connect(lambda: self.seek_backward(1))

        self.shortcut_right = QShortcut(QKeySequence(Qt.Key_Right), self)
        self.shortcut_right.activated.connect(lambda: self.seek_forward())

        self.shortcut_shift_right = QShortcut(QKeySequence("Shift+Right"), self)
        self.shortcut_shift_right.activated.connect(lambda: self.seek_forward(1))

        self.shortcut_up = QShortcut(QKeySequence(Qt.Key_Up), self)
        self.shortcut_up.activated.connect(self.increase_volume)

        self.shortcut_down = QShortcut(QKeySequence(Qt.Key_Down), self)
        self.shortcut_down.activated.connect(self.decrease_volume)

        self.shortcut_ctrl_left = QShortcut(QKeySequence("Ctrl+Left"), self)
        self.shortcut_ctrl_left.activated.connect(self.jump_to_previous_marker)

        self.shortcut_ctrl_right = QShortcut(QKeySequence("Ctrl+Right"), self)
        self.shortcut_ctrl_right.activated.connect(self.jump_to_next_marker)

        self.shortcut_space = QShortcut(QKeySequence("Space"), self)
        self.shortcut_space.activated.connect(self.toggle_play_pause)

    def toggle_sidebar(self):
        if self.sidebar_widget.isVisible():
            self.sidebar_widget.hide()
            self.sidebar_toggle_button.setText(">")
        else:
            self.sidebar_widget.show()
            self.sidebar_toggle_button.setText("<")
        
        self.update_stretch_factors()

    def toggle_section(self):
        current_widget = self.stacked_layout.currentWidget()
        if current_widget.isVisible():
            current_widget.hide()
            self.section_toggle_button.setText("<")
        else:
            current_widget.show()
            self.section_toggle_button.setText(">")
        
        self.update_stretch_factors()

    def update_stretch_factors(self):
        sidebar_visible = self.sidebar_widget.isVisible()
        content_visible = self.stacked_layout.currentWidget().isVisible()

        if sidebar_visible and content_visible:
            # Both Sidebar and Content are visible
            self.main_layout.setStretch(0, 1)  # Sidebar
            self.main_layout.setStretch(1, 4)  # Video Player
            self.main_layout.setStretch(2, 1)  # Content
        elif sidebar_visible and not content_visible:
            # Only Sidebar is visible
            self.main_layout.setStretch(0, 1)  # Sidebar
            self.main_layout.setStretch(1, 4)  # Video Player
            self.main_layout.setStretch(2, 0)  # Content Hidden
        elif not sidebar_visible and content_visible:
            # Only Content is visible
            self.main_layout.setStretch(0, 0)  # Sidebar Hidden
            self.main_layout.setStretch(1, 4)  # Video Player
            self.main_layout.setStretch(2, 1)  # Content
        else:
            # Both Sidebar and Content are hidden
            self.main_layout.setStretch(0, 0)  # Sidebar Hidden
            self.main_layout.setStretch(1, 5)  # Video Player
            self.main_layout.setStretch(2, 0)  # Content Hidden

    def show_sessions(self):
        self.stacked_layout.setCurrentWidget(self.sessions_widget)
        self.sessions_widget.show()
        self.notes_widget.hide()
        self.practice_widget.hide()
        self.section_toggle_button.setText("<")

    def show_notes(self):
        self.stacked_layout.setCurrentWidget(self.notes_widget)
        self.sessions_widget.hide()
        self.notes_widget.show()
        self.practice_widget.hide()
        self.section_toggle_button.setText("<")

    def show_practice(self):
        self.stacked_layout.setCurrentWidget(self.practice_widget)
        self.sessions_widget.hide()
        self.notes_widget.hide()
        self.practice_widget.show()
        self.section_toggle_button.setText("<")

    def create_session(self):
        session_name = self.session_name_input.text().strip()
        if not session_name:
            self.show_notification("Session name cannot be empty.", "warning")
            return

        # Check for duplicate session names
        if any(s.name == session_name for s in self.session_manager.get_sessions()):
            self.show_notification("Session name already exists. Please choose a different name.", "warning")
            return

        # Give user two options: Local video, or Youtube URL
        
        local_or_youtube = QMessageBox()
        local_or_youtube.setWindowTitle("Select Video Source")
        local_or_youtube.setText("Select the source of the video:")
        local_or_youtube.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        local_or_youtube.setDefaultButton(QMessageBox.Yes)
    
        local_button = local_or_youtube.button(QMessageBox.Yes)
        local_button.setText('Local Video')
        youtube_button = local_or_youtube.button(QMessageBox.No)
        youtube_button.setText('Youtube URL')
        
        local_or_youtube.exec()
        
        if local_or_youtube.clickedButton() == local_button:
            print("Local Video")
            # Prompt user to select a local video file
            video_path, _ = QFileDialog.getOpenFileName(
                self, "Select Video File", "", "Video Files (*.mp4 *.avi *.mkv *.mov)"
            )
            if not video_path:
                self.show_notification("No video file selected.", "warning")
                return
        else:
            print("Youtube URL")
            # Prompt user to enter a Youtube URL
            video_path, ok = QInputDialog.getText(self, "Enter Youtube URL", "URL:")
            if not ok or not video_path:
                self.show_notification("No Youtube URL entered.", "warning")
                return
        # Add session to the manager
        session = self.session_manager.add_session(session_name, video_path)

        # Update the sessions list
        self.sessions_list.addItem(f"{session.name}")

        # Show success notification
        self.show_notification(f"Session '{session.name}' created successfully.", "success")

        # Clear the input field
        self.session_name_input.clear()

    def load_session_video(self, item):
        session_name = item.text()
        # Find the session by name
        session = next((s for s in self.session_manager.get_sessions() if s.name == session_name), None)
        if session:
            self.current_session = session
            self.video_player.load_video(session.video_path)
            self.video_player.show()

            # Switch to Notes/Markers section
            self.show_notes()

            # Hide Sessions section
            self.stacked_layout.currentWidget().hide()

            # Clear existing markers and notes
            self.markers_list.clear()
            self.notes_list.clear()
            self.video_player.markers.clear()
            self.video_player.position_slider.markers.clear()

            # Load markers from the session after a delay
            QTimer.singleShot(1000, lambda: self.load_markers(session))
            
        else:
            self.show_notification("Selected session not found.", "error")

    def load_markers(self, session):
        for marker in session.markers:
            self.markers_list.addItem(f"{marker.name}: {self.format_time(marker.start_time)} - {self.format_time(marker.end_time)}")
            self.video_player.add_marker(marker)

            
    def assign_start_marker(self):
        if not self.current_session:
            self.show_notification("Please load a session first.", "warning")
            return

        # Get current video time in seconds
        current_time = self.video_player.player.get_time() // 1000
        if current_time == -1:
            self.show_notification("Cannot retrieve current video time.", "error")
            return

        self.start_marker = current_time
        self.show_notification(f"Start Marker set at {self.format_time(current_time)}.", "info")

    def assign_end_marker(self):
        if not self.current_session:
            self.show_notification("Please load a session first.", "warning")
            return

        if self.start_marker is None:
            self.show_notification("Please assign a start marker first.", "warning")
            return

        # Get current video time in seconds
        end_time = self.video_player.player.get_time() // 1000
        if end_time == -1:
            self.show_notification("Cannot retrieve current video time.", "error")
            return

        if end_time <= self.start_marker:
            self.show_notification("End marker must be after start marker.", "warning")
            return

        # Check for proximity to existing end markers
        proximity_threshold = 5  # seconds
        too_close = False
        for marker in self.video_player.markers:
            if abs(marker.end_time - end_time) <= proximity_threshold:
                too_close = True
                break

        if too_close:
            self.show_notification("End marker is too close to an existing marker.", "warning")
            return

        # Prompt for section name
        section_number = self.get_next_section_number()
        default_name = f"Section {section_number}"
        name, ok = QInputDialog.getText(self, "Section Name", "Enter section name:", text=default_name)
        if ok and name:
            # Assign a random color for the section
            color = self.get_random_color()

            # Create a marker
            marker = Marker(name=name, start_time=self.start_marker, end_time=end_time, color=color)
            self.video_player.add_marker(marker)

            # Add to the markers list
            self.markers_list.addItem(f"{name}: {self.format_time(self.start_marker)} - {self.format_time(end_time)}")

            # Add marker to the current session
            self.current_session.markers.append(marker)
            self.session_manager.save_sessions()

            # Show success notification
            self.show_notification(f"Marker '{name}' added successfully.", "success")

            # Reset start marker
            self.start_marker = None
        else:
            self.show_notification("Section name cannot be empty.", "warning")

    def add_note(self):
        if self.selected_marker is None:
            # Attempt to select marker based on current video time
            current_time = self.video_player.player.get_time() // 1000
            overlapping_markers = [m for m in self.video_player.markers if m.start_time <= current_time <= m.end_time]
            if len(overlapping_markers) == 1:
                self.selected_marker = overlapping_markers[0]
            elif len(overlapping_markers) == 0:
                self.show_notification("No marker section at the current time.", "warning")
                return
            else:
                self.show_notification("Multiple marker sections at the current time.", "warning")
                return
            
        was_playing = self.video_player.player.is_playing()

        # Ensure the video is paused
        if self.video_player.player.is_playing():
            self.video_player.play_pause()

        # Open a popup to write a note
        note, ok = QInputDialog.getText(self, "Add Note", "Enter your note:")
        if ok and note:
            # Add note to the selected marker
            self.selected_marker.notes.append(note)
            self.notes_list.addItem(note)
            self.show_notification("Note added successfully.", "success")
        elif ok:
            self.show_notification("Note cannot be empty.", "warning")

        # If the video was playing, resume playback
        if was_playing:
            self.video_player.play()
            

                
        # Save the session
        self.session_manager.save_sessions()


    def select_marker(self, item):
        marker_text = item.text()
        marker_name = marker_text.split(":")[0]
        marker = next((m for m in self.video_player.markers if m.name == marker_name), None)
        if marker:
            self.selected_marker = marker
            # Populate notes for this marker
            self.notes_list.clear()
            for note in marker.notes:
                self.notes_list.addItem(note)
        else:
            self.selected_marker = None

    def unselect_marker(self):
        self.selected_marker = None
        self.show_notification("Marker unselected.", "info")
        self.notes_list.clear()

        # Automatically select the marker at current time if exactly one
        current_time = self.video_player.player.get_time() // 1000
        overlapping_markers = [m for m in self.video_player.markers if m.start_time <= current_time <= m.end_time]
        if len(overlapping_markers) == 1:
            self.selected_marker = overlapping_markers[0]
            # Highlight the marker in the markers_list
            for i in range(self.markers_list.count()):
                item = self.markers_list.item(i)
                if item.text().startswith(self.selected_marker.name + ":"):
                    self.markers_list.setCurrentRow(i)
                    # Populate notes
                    self.notes_list.clear()
                    for note in self.selected_marker.notes:
                        self.notes_list.addItem(note)
                    break
        elif len(overlapping_markers) > 1:
            self.show_notification("Multiple marker sections at the current time.", "warning")

    def display_marker(self, marker):
        # Add marker to the slider visually
        video_length = self.video_player.player.get_length() / 1000.0  # in seconds
        if video_length > 0:
            start_position = marker.start_time / video_length
            end_position = marker.end_time / video_length
            self.video_player.position_slider.add_marker(start_position, marker.color)
            self.video_player.position_slider.add_marker(end_position, marker.color)
    def show_notification(self, message, msg_type="info"):
        """
        Display a less intrusive notification using the status bar.

        msg_type can be "info", "warning", "error", or "success".
        """
        if msg_type == "info":
            self.status_bar.showMessage(message, 3000)  # Display for 3 seconds
        elif msg_type == "warning":
            self.status_bar.showMessage(f"Warning: {message}", 3000)
        elif msg_type == "error":
            self.status_bar.showMessage(f"Error: {message}", 3000)
        elif msg_type == "success":
            self.status_bar.showMessage(f"Success: {message}", 3000)
        else:
            self.status_bar.showMessage(message, 3000)

    def get_next_section_number(self):
        # Auto-increment section number based on existing markers
        existing_sections = self.markers_list.count()
        return existing_sections + 1

    def get_random_color(self):
        # Generate a random color in hex format
        r = lambda: random.randint(0,255)
        return f'#{r():02x}{r():02x}{r():02x}'

    # Keybinding Functions

    def seek_backward(self, seconds=5):
        current_time = self.video_player.player.get_time() // 1000
        new_time = max(current_time - seconds, 0)
        self.video_player.set_time(new_time)

    def seek_forward(self, seconds=5):
        current_time = self.video_player.player.get_time() // 1000
        total_time = self.video_player.player.get_length() // 1000
        new_time = min(current_time + seconds, total_time)
        self.video_player.set_time(new_time)

    def increase_volume(self):
        current_volume = self.video_player.player.audio_get_volume()
        new_volume = min(current_volume + 5, 100)
        self.video_player.player.audio_set_volume(new_volume)
        self.show_notification(f"Volume: {new_volume}%", "info")

    def decrease_volume(self):
        current_volume = self.video_player.player.audio_get_volume()
        new_volume = max(current_volume - 5, 0)
        self.video_player.player.audio_set_volume(new_volume)
        self.show_notification(f"Volume: {new_volume}%", "info")

    def jump_to_previous_marker(self):
        if not self.current_session:
            self.show_notification("Please load a session first.", "warning")
            return

        current_time = self.video_player.player.get_time() // 1000
        previous_markers = [m for m in self.video_player.markers if m.start_time < current_time]
        if previous_markers:
            target_marker = max(previous_markers, key=lambda m: m.start_time)
            self.video_player.set_time(target_marker.start_time)
            self.show_notification(f"Jumped to previous marker: {target_marker.name}", "info")
        else:
            self.show_notification("No previous marker available.", "info")

    def jump_to_next_marker(self):
        if not self.current_session:
            self.show_notification("Please load a session first.", "warning")
            return

        current_time = self.video_player.player.get_time() // 1000
        next_markers = [m for m in self.video_player.markers if m.start_time > current_time]
        if next_markers:
            target_marker = min(next_markers, key=lambda m: m.start_time)
            self.video_player.set_time(target_marker.start_time)
            self.show_notification(f"Jumped to next marker: {target_marker.name}", "info")
        else:
            self.show_notification("No next marker available.", "info")

    def toggle_play_pause(self):
        if self.practice_mode.practice_active:
            self.video_player.play_pause()
        else:
            self.video_player.play_pause()

    def monitor_marker_transition(self):
        """
        Monitor the playback time to handle automatic marker selection and highlighting.
        """
        # If video is not playing, do nothing
        if not self.video_player.player.is_playing():
            return
        current_time = self.video_player.player.get_time() // 1000
        overlapping_markers = [m for m in self.video_player.markers if m.start_time <= current_time <= m.end_time]
        if len(overlapping_markers) == 1:
            marker = overlapping_markers[0]
            if self.selected_marker != marker:
                self.selected_marker = marker
                # Highlight the marker in the markers_list
                for i in range(self.markers_list.count()):
                    item = self.markers_list.item(i)
                    if item.text().startswith(marker.name + ":"):
                        self.markers_list.setCurrentRow(i)
                        # Populate notes
                        self.notes_list.clear()
                        for note in marker.notes:
                            self.notes_list.addItem(note)
                        break
        elif len(overlapping_markers) > 1:
            self.show_notification("Multiple marker sections at the current time.", "warning")


    # Voice Control
    def switch_section(self,section):
        print("Switching to section: ",section)
        if section.lower() == "sessions":
            self.show_sessions()
        elif section.lower() == "notes/markers":
            self.show_notes()
            
    def change_playback_speed(self,speed):
        print("Changing playback speed to: ",speed)
        self.video_player.set_playback_speed(speed)
        
    def change_volume(self,volume):
        print("Changing volume to: ",volume)
        self.video_player.player.audio_set_volume(volume)
        
    def move_to_time(self,time):
        print("Moving to time: ",time)
        self.video_player.set_time(time)
        
    def move_forward_backward(self,direction,time):
        print(f"Moving {direction} by {time}")
        if direction.lower() == "forward":
            self.seek_forward(time)
        elif direction.lower() == "backward":
            self.seek_backward(time)
            
    def create_new_session(self,name):
        print("Creating new session with name: ",name)
        self.session_name_input.setText(name)
        self.create_session()
    
    class Item:
        def __init__(self, text):
            self._text = text

        def text(self):
            return self._text

    def load_session(self,name):
        print("Loading session with name: ",name)
        # Fuzzy search for the session name
        session_name = name
        sessions = [s.name for s in self.session_manager.get_sessions()]
        print("Sessions: ",sessions)
        match = None
        for session in sessions:
            if fuzz.ratio(session, session_name) >= 80:
                match = session
                break
        if match:
            print("Match found: ",match)
            item = self.Item("session_name")
            self.load_session_video(item)
        else:
            print("No match found.")
            self.show_notification("Session not found.", "error")