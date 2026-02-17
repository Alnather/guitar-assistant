# ui/components.py

from PySide6.QtWidgets import QSlider
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QColor, QPen

class ClickableSlider(QSlider):
    clicked_at = Signal(float)  # Signal emits the position as a float between 0 and 1

    def __init__(self, orientation=Qt.Horizontal, parent=None):
        super(ClickableSlider, self).__init__(orientation, parent)
        self.markers = []  # List of tuples: (position, color)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            # Calculate the position based on the click
            relative_pos = event.position().x() / self.width()
            relative_pos = max(0.0, min(1.0, relative_pos))  # Clamp between 0 and 1
            self.clicked_at.emit(relative_pos)
            # Optionally, set the slider position visually
            self.setValue(int(relative_pos * self.maximum()))
        super(ClickableSlider, self).mousePressEvent(event)

    def add_marker(self, position, color):
        # position: float between 0 and 1
        self.markers.append((position, color))
        self.update()

    def paintEvent(self, event):
        super(ClickableSlider, self).paintEvent(event)

        painter = QPainter(self)
        pen = QPen()
        pen.setWidth(2)

        for pos, color in self.markers:
            pen.setColor(QColor(color))
            painter.setPen(pen)
            # Calculate the x position
            x = pos * self.width()
            # Draw a vertical line at the marker position
            painter.drawLine(int(x), 0, int(x), self.height())

        painter.end()
