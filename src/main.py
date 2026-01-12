"""
Fillit - Windows 11 Autocomplete App

Main entry point that orchestrates all components.
"""

import sys
import signal
import threading
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer, QObject, pyqtSignal

from src.config import config
from src.keyboard_hook import KeyboardHook
from src.text_extractor import text_extractor
from src.text_injector import text_injector
from src.llm_client import llm_client
from src.overlay import SuggestionOverlay


# Global reference for signal handler
_app_instance = None


def signal_handler(signum, frame):
    """Handle Ctrl+C signal."""
    print('\nShutting down...')
    if _app_instance:
        _app_instance.keyboard_hook.stop()
        _app_instance.app.quit()
    sys.exit(0)


class AppSignals(QObject):
    """Signals for thread-safe communication from keyboard hook to Qt main thread."""
    trigger_requested = pyqtSignal()
    accept_requested = pyqtSignal()
    dismiss_requested = pyqtSignal()


class FillitApp:
    """Main application class that coordinates all components."""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.overlay = SuggestionOverlay()
        
        # Signals for thread-safe keyboard event handling
        self.signals = AppSignals()
        self.signals.trigger_requested.connect(self._handle_trigger)
        self.signals.accept_requested.connect(self._handle_accept)
        self.signals.dismiss_requested.connect(self._handle_dismiss)
        
        self.keyboard_hook = KeyboardHook(
            on_trigger=lambda: self.signals.trigger_requested.emit(),
            on_accept=lambda: self.signals.accept_requested.emit(),
            on_dismiss=lambda: self.signals.dismiss_requested.emit(),
            on_other_key=lambda: self.signals.dismiss_requested.emit() if config.DISMISS_ON_TYPING else None,
            auto_trigger_delay_ms=config.AUTO_TRIGGER_DELAY_MS if config.AUTO_TRIGGER_ENABLED else 0
        )
        
        self._is_loading = False
    
    def _handle_trigger(self):
        """Handle trigger hotkey (Ctrl+Space)."""
        if self._is_loading:
            return
        
        print('Trigger activated')
        
        # Run LLM call in background thread
        thread = threading.Thread(target=self._fetch_and_show_suggestion)
        thread.daemon = True
        thread.start()
    
    def _fetch_and_show_suggestion(self):
        """Fetch suggestion from LLM and display it (runs in background thread)."""
        self._is_loading = True
        
        try:
            # Extract text from focused control
            text, rect = text_extractor.get_focused_text()
            
            if not text.strip():
                print('No text to complete')
                self._is_loading = False
                return
            
            print(f'Extracted text: "{text[:50]}..."')
            
            # Get completion from LLM
            suggestion = llm_client.get_completion(text)
            
            if not suggestion:
                print('No suggestion received')
                self._is_loading = False
                return
            
            print(f'Suggestion: "{suggestion[:50]}..."')
            
            # Calculate overlay position - try to get caret position for inline placement
            caret_pos = text_extractor.get_caret_position()
            
            if caret_pos:
                # Position right at the caret (inline with text)
                x = caret_pos[0]
                y = caret_pos[1]
                print(f'Using caret position: ({x}, {y})')
            elif rect:
                # Fallback: position at end of textbox
                x = rect[0] + 50
                y = rect[1]
                print(f'Using textbox rect: ({x}, {y})')
            else:
                # Last resort: center of screen
                screen = self.app.primaryScreen()
                if screen:
                    geo = screen.availableGeometry()
                    x = geo.center().x()
                    y = geo.center().y()
                else:
                    x, y = 500, 300
                print(f'Using screen center: ({x}, {y})')
            
            # Show overlay (thread-safe)
            self.overlay.show_suggestion(suggestion, x, y)
            self.keyboard_hook.set_suggestion_active(True)
            
        except Exception as e:
            print(f'Error fetching suggestion: {e}')
        finally:
            self._is_loading = False
    
    def _handle_accept(self):
        """Handle accept hotkey (Ctrl+Right)."""
        suggestion = self.overlay.get_current_suggestion()
        
        if suggestion:
            print(f'Accepting: "{suggestion[:30]}..."')
            
            # Hide overlay first
            self.overlay.hide_suggestion()
            self.keyboard_hook.set_suggestion_active(False)
            
            # Inject the text (with small delay to ensure overlay is hidden)
            QTimer.singleShot(50, lambda: text_injector.inject(suggestion))
    
    def _handle_dismiss(self):
        """Handle dismiss (Escape or other key)."""
        if self.overlay.get_current_suggestion():
            print('Dismissing suggestion')
            self.overlay.hide_suggestion()
            self.keyboard_hook.set_suggestion_active(False)
    
    def run(self):
        """Start the application."""
        # Validate configuration
        errors = config.validate()
        if errors:
            for error in errors:
                print(f'Configuration error: {error}')
            print('\nPlease set up your .env file based on .env.example')
            return 1
        
        print('='*50)
        print('Fillit - Windows 11 Autocomplete')
        print('='*50)
        print()
        print('Hotkeys:')
        print('  Ctrl+Space  - Trigger autocomplete')
        print('  Ctrl+Right  - Accept suggestion')
        print('  Escape      - Dismiss suggestion')
        print()
        print('Running... Press Ctrl+C to exit.')
        print()
        
        # Start keyboard hook
        self.keyboard_hook.start()
        
        # Timer to allow Python to process signals (enables Ctrl+C on Windows)
        signal_timer = QTimer()
        signal_timer.timeout.connect(lambda: None)  # Just let Python run
        signal_timer.start(500)  # Check every 500ms
        
        try:
            # Run Qt event loop
            return self.app.exec()
        finally:
            signal_timer.stop()
            self.keyboard_hook.stop()


def main():
    """Entry point."""
    global _app_instance
    
    # Register signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    _app_instance = FillitApp()
    sys.exit(_app_instance.run())


if __name__ == '__main__':
    main()
