# managers/session_manager.py

import json
import os
from models.session import Session

class SessionManager:
    def __init__(self, storage_path="data/sessions.json"):
        self.sessions = []
        self.storage_path = storage_path
        self.load_sessions()
        

    def add_session(self, name, video_path):
        session = Session(name, video_path)
        self.sessions.append(session)
        self.save_sessions()
        return session

    def get_sessions(self):
        return self.sessions

    def save_sessions(self):
        try:
            data = [session.to_dict() for session in self.sessions]
            os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
            with open(self.storage_path, "w") as f:
                json.dump(data, f, indent=4)
            print(f"Sessions saved to {self.storage_path}")
        except Exception as e:
            print(f"Failed to save sessions: {e}")
            # Optionally, handle the error (e.g., notify the user)

    def load_sessions(self):
        if not os.path.isfile(self.storage_path):
            print(f"No existing session file found at {self.storage_path}. Starting fresh.")
            return

        try:
            with open(self.storage_path, "r") as f:
                data = json.load(f)
                self.sessions = [Session.from_dict(session_data) for session_data in data]
            print(f"Loaded {len(self.sessions)} sessions from {self.storage_path}")
        except Exception as e:
            print(f"Failed to load sessions: {e}")
            self.sessions = []

    def save_session(self, session):
        """Save a single session."""
        self.save_sessions()

    def remove_session(self, session_name):
        self.sessions = [s for s in self.sessions if s.name != session_name]
        self.save_sessions()
