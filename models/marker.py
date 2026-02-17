# models/marker.py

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

    @staticmethod
    def from_dict(data):
        return Marker(
            name=data["name"],
            start_time=data["start_time"],
            end_time=data["end_time"],
            color=data["color"],
            notes=data.get("notes", [])
        )
