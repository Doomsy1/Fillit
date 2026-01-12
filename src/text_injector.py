"""
Text injection into focused applications using clipboard.
"""

import time
import pyperclip
import pyautogui


class TextInjector:
    """Injects text into the focused application."""
    
    def __init__(self):
        # Disable pyautogui's fail-safe (moving mouse to corner)
        pyautogui.FAILSAFE = False
        # Reduce pause between actions
        pyautogui.PAUSE = 0.02
    
    def inject(self, text: str) -> bool:
        """
        Inject text into the focused application using clipboard.
        
        This method:
        1. Saves the current clipboard content
        2. Copies the new text to clipboard
        3. Pastes it using Ctrl+V
        4. Restores the original clipboard content
        
        Args:
            text: The text to inject
            
        Returns:
            True if successful, False otherwise
        """
        if not text:
            return False
        
        try:
            # Save original clipboard content
            original_clipboard = ''
            try:
                original_clipboard = pyperclip.paste()
            except Exception:
                pass
            
            # Copy new text to clipboard
            pyperclip.copy(text)
            
            # Small delay to ensure clipboard is ready
            time.sleep(0.05)
            
            # Paste using Ctrl+V
            pyautogui.hotkey('ctrl', 'v')
            
            # Small delay before restoring clipboard
            time.sleep(0.1)
            
            # Restore original clipboard
            try:
                pyperclip.copy(original_clipboard)
            except Exception:
                pass
            
            return True
            
        except Exception as e:
            print(f'Text injection error: {e}')
            return False


# Singleton instance
text_injector = TextInjector()
