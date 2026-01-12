"""
Global keyboard hook for detecting hotkeys.
"""

from pynput import keyboard
from typing import Callable
import threading


class KeyboardHook:
    """
    Global keyboard listener for trigger, accept, and dismiss hotkeys.
    Also supports auto-triggering after a typing pause.
    """
    
    def __init__(
        self,
        on_trigger: Callable[[], None],
        on_accept: Callable[[], None],
        on_dismiss: Callable[[], None],
        on_other_key: Callable[[], None] | None = None,
        auto_trigger_delay_ms: int = 0  # 0 = disabled
    ):
        """
        Initialize the keyboard hook.
        
        Args:
            on_trigger: Called when Ctrl+Space is pressed or auto-triggered
            on_accept: Called when Ctrl+Right is pressed
            on_dismiss: Called when Escape is pressed
            on_other_key: Called when any other key is pressed (for dismiss on typing)
            auto_trigger_delay_ms: Auto-trigger after this many ms of no typing (0 = disabled)
        """
        self.on_trigger = on_trigger
        self.on_accept = on_accept
        self.on_dismiss = on_dismiss
        self.on_other_key = on_other_key
        self.auto_trigger_delay_ms = auto_trigger_delay_ms
        
        self.listener = None
        self.pressed_keys = set()
        self.suggestion_active = False
        
        # Auto-trigger debounce timer
        self._auto_trigger_timer: threading.Timer | None = None
        self._timer_lock = threading.Lock()
    
    def set_suggestion_active(self, active: bool):
        """Set whether a suggestion is currently being displayed."""
        self.suggestion_active = active
        # Cancel auto-trigger if suggestion is shown
        if active:
            self._cancel_auto_trigger()
    
    def _cancel_auto_trigger(self):
        """Cancel any pending auto-trigger timer."""
        with self._timer_lock:
            if self._auto_trigger_timer:
                self._auto_trigger_timer.cancel()
                self._auto_trigger_timer = None
    
    def _reset_auto_trigger(self):
        """Reset the auto-trigger timer (called on each keystroke)."""
        if self.auto_trigger_delay_ms <= 0:
            return
        
        with self._timer_lock:
            # Cancel existing timer
            if self._auto_trigger_timer:
                self._auto_trigger_timer.cancel()
            
            # Don't start timer if suggestion is already active
            if self.suggestion_active:
                return
            
            # Start new timer
            delay_sec = self.auto_trigger_delay_ms / 1000.0
            self._auto_trigger_timer = threading.Timer(delay_sec, self._on_auto_trigger)
            self._auto_trigger_timer.daemon = True
            self._auto_trigger_timer.start()
    
    def _on_auto_trigger(self):
        """Called when auto-trigger timer fires."""
        if not self.suggestion_active:
            print('Auto-trigger: typing pause detected')
            self.on_trigger()
    
    def _is_typing_key(self, key) -> bool:
        """Check if a key is a typing key (letters, numbers, space, punctuation)."""
        # Check if it's a character key
        try:
            if hasattr(key, 'char') and key.char:
                return True
        except AttributeError:
            pass
        
        # Include space, backspace, and other typing-related keys
        typing_keys = {
            keyboard.Key.space,
            keyboard.Key.backspace,
            keyboard.Key.delete,
            keyboard.Key.enter,
        }
        return key in typing_keys
    
    def _on_press(self, key):
        """Handle key press events."""
        try:
            # Track pressed keys
            self.pressed_keys.add(key)
            
            # Check for Ctrl+Space (manual trigger)
            ctrl_pressed = (
                keyboard.Key.ctrl_l in self.pressed_keys or
                keyboard.Key.ctrl_r in self.pressed_keys
            )
            
            if ctrl_pressed and keyboard.Key.space in self.pressed_keys:
                self._cancel_auto_trigger()
                self.on_trigger()
                return
            
            # Check for Ctrl+Right (accept)
            if ctrl_pressed and keyboard.Key.right in self.pressed_keys:
                if self.suggestion_active:
                    self._cancel_auto_trigger()
                    self.on_accept()
                return
            
            # Check for Escape (dismiss)
            if key == keyboard.Key.esc:
                if self.suggestion_active:
                    self._cancel_auto_trigger()
                    self.on_dismiss()
                return
            
            # If suggestion is active and user types something else, dismiss
            if self.suggestion_active and self.on_other_key:
                if self._is_typing_key(key):
                    self.on_other_key()
            
            # Reset auto-trigger timer on typing keys
            if self._is_typing_key(key):
                self._reset_auto_trigger()
                    
        except Exception as e:
            print(f'Keyboard hook error: {e}')
    
    def _on_release(self, key):
        """Handle key release events."""
        try:
            self.pressed_keys.discard(key)
        except Exception:
            pass
    
    def start(self):
        """Start listening for keyboard events."""
        self.listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
            suppress=False  # Don't block keys from reaching applications
        )
        self.listener.start()
        if self.auto_trigger_delay_ms > 0:
            print(f'Keyboard hook started (auto-trigger: {self.auto_trigger_delay_ms}ms)')
        else:
            print('Keyboard hook started')
    
    def stop(self):
        """Stop listening for keyboard events."""
        self._cancel_auto_trigger()
        if self.listener:
            self.listener.stop()
            self.listener = None
            print('Keyboard hook stopped')
