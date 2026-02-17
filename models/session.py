# models/session.py

from .marker import Marker

class Session:
    def __init__(self, name, video_path, markers=None, notes=None):
        self.name = name
        self.video_path = video_path
        self.markers = markers if markers else []
        self.notes = notes if notes else []

    def to_dict(self):
        return {
            "name": self.name,
            "video_path": self.video_path,
            "markers": [marker.to_dict() for marker in self.markers],
            "notes": [note.to_dict() for note in self.notes]
        }

    @staticmethod
    def from_dict(data):
        markers = [Marker.from_dict(m) for m in data.get("markers", [])]
        notes = [Note.from_dict(n) for n in data.get("notes", [])]
        return Session(name=data["name"], video_path=data["video_path"], markers=markers, notes=notes)
