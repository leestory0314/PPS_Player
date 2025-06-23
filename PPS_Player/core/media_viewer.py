# 📜 Version History
# v1.0.0 | 2025-06-11 | Initial creation of MediaViewer module

from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, QTimer
import os
import logging

logger = logging.getLogger(__name__)

class MediaViewer(QWidget):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.media_paths = config.get("media_paths", [])
        self.media_rolling = config.get("media_rolling", False)
        self.bottom_height = config.get("bottom_height", 320)

        self.setFixedHeight(self.bottom_height)
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.label)

        self.current_index = 0
        self.update_media()

        if self.media_rolling and len(self.media_paths) > 1:
            self.timer = QTimer()
            self.timer.timeout.connect(self.next_media)
            self.timer.start(5000)  # 5 seconds interval

    def update_media(self):
        if not self.media_paths:
            logger.warning("MediaViewer: No media paths found.")
            self.label.setText("No Media")
            return

        media_path = self.media_paths[self.current_index]
        full_path = os.path.join(os.getcwd(), media_path)
        if os.path.exists(full_path):
            pixmap = QPixmap(full_path)
            if pixmap.isNull():
                logger.warning(f"MediaViewer: Failed to load image from {full_path}")
                self.label.setText("Invalid Media")
            else:
                self.label.setPixmap(pixmap.scaledToHeight(self.bottom_height, Qt.TransformationMode.SmoothTransformation))
        else:
            logger.error(f"MediaViewer: Media file not found: {full_path}")
            self.label.setText("Media Not Found")

    def next_media(self):
        self.current_index = (self.current_index + 1) % len(self.media_paths)
        self.update_media()
