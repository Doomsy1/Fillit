"""
Text extraction from focused Windows UI elements using UI Automation.
"""

import ctypes
from ctypes import wintypes
import uiautomation as auto


# Windows API for caret position and font info
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

# Set proper return types for Windows API functions
user32.GetDC.restype = wintypes.HDC
user32.GetDC.argtypes = [wintypes.HWND]
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
gdi32.GetDeviceCaps.argtypes = [wintypes.HDC, ctypes.c_int]
gdi32.GetDeviceCaps.restype = ctypes.c_int


class GUITHREADINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("hwndActive", wintypes.HWND),
        ("hwndFocus", wintypes.HWND),
        ("hwndCapture", wintypes.HWND),
        ("hwndMenuOwner", wintypes.HWND),
        ("hwndMoveSize", wintypes.HWND),
        ("hwndCaret", wintypes.HWND),
        ("rcCaret", wintypes.RECT),
    ]


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class TextExtractor:
    """Extracts text from the currently focused UI element."""
    
    def __init__(self):
        self._last_caret_height = None  # Cache caret height for font estimation
    
    def get_caret_position(self) -> tuple[int, int] | None:
        """
        Get the screen position of the text caret (cursor).
        
        Returns:
            (x, y) screen coordinates of the caret, or None if unavailable
        """
        # Try method 1: Win32 GetGUIThreadInfo (works for classic Win32 apps)
        try:
            gui_info = GUITHREADINFO()
            gui_info.cbSize = ctypes.sizeof(GUITHREADINFO)
            
            foreground_hwnd = user32.GetForegroundWindow()
            thread_id = user32.GetWindowThreadProcessId(foreground_hwnd, None)
            
            result = user32.GetGUIThreadInfo(thread_id, ctypes.byref(gui_info))
            
            if result:
                caret_rect = gui_info.rcCaret
                caret_hwnd = gui_info.hwndCaret
                focus_hwnd = gui_info.hwndFocus
                
                print(f'GUI Thread Info: caret_hwnd={caret_hwnd}, focus_hwnd={focus_hwnd}')
                print(f'Caret rect: ({caret_rect.left},{caret_rect.top},{caret_rect.right},{caret_rect.bottom})')
                
                # Cache caret height for font size estimation
                caret_height = caret_rect.bottom - caret_rect.top
                if caret_height > 0:
                    self._last_caret_height = caret_height
                
                # Use focus window if caret window is not set
                target_hwnd = caret_hwnd if caret_hwnd else focus_hwnd
                
                if target_hwnd and (caret_rect.right > 0 or caret_rect.bottom > 0):
                    point = POINT()
                    point.x = caret_rect.right
                    point.y = caret_rect.top
                    
                    if user32.ClientToScreen(target_hwnd, ctypes.byref(point)):
                        print(f'Screen caret position: ({point.x}, {point.y})')
                        return (point.x, point.y)
                else:
                    print('No valid caret rect found')
            else:
                print(f'GetGUIThreadInfo failed')
                
        except Exception as e:
            print(f'Caret API error: {e}')
        
        # Try method 2: UI Automation TextPattern selection
        try:
            focused = auto.GetFocusedControl()
            if focused:
                # Try to get selection/caret bounding box
                text_pattern = focused.GetTextPattern()
                if text_pattern:
                    selection = text_pattern.GetSelection()
                    if selection:
                        for text_range in selection:
                            rects = text_range.GetBoundingRectangles()
                            if rects and len(rects) >= 4:
                                x = int(rects[0] + rects[2])
                                y = int(rects[1])
                                print(f'TextPattern caret: ({x}, {y})')
                                return (x, y)
        except Exception as e:
            print(f'TextPattern error: {e}')
        
        print('All caret detection methods failed')
        return None
    
    def get_focused_text(self) -> tuple[str, tuple[int, int, int, int] | None]:
        """
        Get text from the currently focused control.
        
        Returns:
            Tuple of (text_content, bounding_rect)
            bounding_rect is (left, top, right, bottom) or None if unavailable
        """
        try:
            # Get the focused control
            focused = auto.GetFocusedControl()
            if not focused:
                return '', None
            
            text = ''
            rect = None
            
            # Try to get bounding rectangle for overlay positioning
            try:
                rect = focused.BoundingRectangle
                if rect:
                    rect = (rect.left, rect.top, rect.right, rect.bottom)
            except Exception:
                pass
            
            # Try ValuePattern first (works for most text inputs)
            try:
                value_pattern = focused.GetValuePattern()
                if value_pattern:
                    text = value_pattern.Value or ''
                    return text, rect
            except Exception:
                pass
            
            # Try TextPattern (for rich text controls)
            try:
                text_pattern = focused.GetTextPattern()
                if text_pattern:
                    text = text_pattern.DocumentRange.GetText(-1) or ''
                    return text, rect
            except Exception:
                pass
            
            # Fallback: try to get Name property
            try:
                text = focused.Name or ''
            except Exception:
                pass
            
            return text, rect
            
        except Exception as e:
            print(f'Text extraction error: {e}')
            return '', None
    
    def is_text_input_focused(self) -> bool:
        """Check if the focused control is a text input."""
        try:
            focused = auto.GetFocusedControl()
            if not focused:
                return False
            
            # Check control type
            control_type = focused.ControlTypeName
            text_types = ['Edit', 'Document', 'Text']
            
            return any(t in control_type for t in text_types)
            
        except Exception:
            return False
    
    def get_font_size(self) -> int | None:
        """
        Get the font size of the focused control.
        
        Returns:
            Font size in points, or None if unavailable
        """
        # Method 1: Try WM_GETFONT (works for classic Win32 apps)
        try:
            foreground_hwnd = user32.GetForegroundWindow()
            gui_info = GUITHREADINFO()
            gui_info.cbSize = ctypes.sizeof(GUITHREADINFO)
            
            thread_id = user32.GetWindowThreadProcessId(foreground_hwnd, None)
            
            if user32.GetGUIThreadInfo(thread_id, ctypes.byref(gui_info)):
                focus_hwnd = gui_info.hwndFocus
                
                if focus_hwnd:
                    WM_GETFONT = 0x0031
                    hfont = user32.SendMessageW(focus_hwnd, WM_GETFONT, 0, 0)
                    
                    if hfont:
                        class LOGFONTW(ctypes.Structure):
                            _fields_ = [
                                ("lfHeight", wintypes.LONG),
                                ("lfWidth", wintypes.LONG),
                                ("lfEscapement", wintypes.LONG),
                                ("lfOrientation", wintypes.LONG),
                                ("lfWeight", wintypes.LONG),
                                ("lfItalic", wintypes.BYTE),
                                ("lfUnderline", wintypes.BYTE),
                                ("lfStrikeOut", wintypes.BYTE),
                                ("lfCharSet", wintypes.BYTE),
                                ("lfOutPrecision", wintypes.BYTE),
                                ("lfClipPrecision", wintypes.BYTE),
                                ("lfQuality", wintypes.BYTE),
                                ("lfPitchAndFamily", wintypes.BYTE),
                                ("lfFaceName", wintypes.WCHAR * 32),
                            ]
                        
                        logfont = LOGFONTW()
                        result = gdi32.GetObjectW(hfont, ctypes.sizeof(LOGFONTW), ctypes.byref(logfont))
                        
                        if result:
                            height = abs(logfont.lfHeight)
                            hdc = user32.GetDC(None)
                            dpi = gdi32.GetDeviceCaps(hdc, 90)
                            user32.ReleaseDC(None, hdc)
                            
                            if dpi > 0:
                                font_size = int((height * 72) / dpi)
                                print(f'WM_GETFONT font size: {font_size}pt')
                                return font_size
        except Exception as e:
            print(f'WM_GETFONT error: {e}')
        
        # Method 2: Use cached caret height (works for modern apps like Windows 11 Notepad)
        if self._last_caret_height and self._last_caret_height > 0:
            # Caret height is roughly line height, which is ~1.2x font size
            # Convert pixel height to approximate point size
            hdc = user32.GetDC(None)
            dpi = gdi32.GetDeviceCaps(hdc, 90)
            user32.ReleaseDC(None, hdc)
            
            if dpi > 0:
                # Font size in points = (pixels * 72) / DPI / 1.2 (line height factor)
                font_size = int((self._last_caret_height * 72) / dpi / 1.2)
                print(f'Caret-based font size: {font_size}pt (caret_height={self._last_caret_height}px, DPI={dpi})')
                return font_size
        
        return None


# Singleton instance
text_extractor = TextExtractor()
