"""
PyQt6 overlay window for displaying ghost text suggestions.
"""

from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt6.QtGui import QFont, QFontMetrics

from src.config import config


class OverlaySignals(QObject):
    """Signals for thread-safe overlay updates."""
    show_suggestion = pyqtSignal(str, int, int)
    hide_suggestion = pyqtSignal()


class SuggestionOverlay(QWidget):
    """Transparent overlay window for displaying suggestions."""
    
    def __init__(self):
        super().__init__()
        
        self.signals = OverlaySignals()
        self.signals.show_suggestion.connect(self._show_at)
        self.signals.hide_suggestion.connect(self._hide)
        
        self.current_suggestion = ''
        
        self._setup_window()
        self._setup_label()
    
    def _setup_window(self):
        """Configure window properties for overlay behavior."""
        # Frameless, transparent, always on top, tool window (no taskbar)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool |
            Qt.WindowType.WindowTransparentForInput  # Click-through
        )
        
        # Transparent background
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        
        # Don't steal focus
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    
    def _setup_label(self):
        """Configure the suggestion text label."""
        # Use a layout to properly size the widget
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.label = QLabel()
        self.label.setStyleSheet(f'''
            color: {config.OVERLAY_TEXT_COLOR};
            background: {config.OVERLAY_BACKGROUND};
            padding: 0px 0px;
        ''')
        
        font = QFont(config.OVERLAY_FONT_FAMILY, config.OVERLAY_FONT_SIZE)
        self.label.setFont(font)
        self.label.setWordWrap(False)
        
        layout.addWidget(self.label)
    
    def show_suggestion(self, text: str, x: int, y: int):
        """
        Thread-safe method to show a suggestion.
        Position is determined at display time using caret position.
        
        Args:
            text: The suggestion text to display
            x: X coordinate hint (fallback if caret not found)
            y: Y coordinate hint (fallback if caret not found)
        """
        self.signals.show_suggestion.emit(text, x, y)
    
    def _show_at(self, text: str, fallback_x: int, fallback_y: int):
        """Internal method to show the overlay (runs on main thread)."""
        from src.text_extractor import text_extractor
        
        self.current_suggestion = text
        self.label.setText(text)
        
        # Get font size from target app and apply it
        detected_font_size = text_extractor.get_font_size()
        if detected_font_size and detected_font_size > 0:
            font = QFont(config.OVERLAY_FONT_FAMILY, detected_font_size)
        else:
            font = QFont(config.OVERLAY_FONT_FAMILY, config.OVERLAY_FONT_SIZE)
        self.label.setFont(font)
        
        # Get FRESH caret position right now (most accurate)
        caret_pos = text_extractor.get_caret_position()
        
        if caret_pos:
            x = caret_pos[0] + config.OVERLAY_OFFSET_X
            y = caret_pos[1] + config.OVERLAY_OFFSET_Y
            print(f'Using fresh caret position: ({x}, {y})')
        else:
            x = fallback_x + config.OVERLAY_OFFSET_X
            y = fallback_y + config.OVERLAY_OFFSET_Y
            print(f'Using fallback position: ({x}, {y})')
        
        # Adjust position to not go off-screen
        screen = QApplication.primaryScreen()
        if screen:
            screen_rect = screen.availableGeometry()
            
            # Get label size after setting text
            self.adjustSize()
            width = self.width()
            height = self.height()
            
            # Ensure overlay stays on screen
            if x + width > screen_rect.right():
                x = screen_rect.right() - width
            if y + height > screen_rect.bottom():
                y = y - height  # Show above instead
            
            # Ensure we're within screen bounds
            x = max(screen_rect.left(), x)
            y = max(screen_rect.top(), y)
        
        print(f'Overlay: showing at ({x}, {y}), size: {self.width()}x{self.height()}, text: "{text[:30]}..."')
        
        self.move(x, y)
        self.show()
        self.raise_()
    
    def hide_suggestion(self):
        """Thread-safe method to hide the overlay."""
        self.signals.hide_suggestion.emit()
    
    def _hide(self):
        """Internal method to hide the overlay (runs on main thread)."""
        self.current_suggestion = ''
        self.hide()
    
    def get_current_suggestion(self) -> str:
        """Get the currently displayed suggestion."""
        return self.current_suggestion
