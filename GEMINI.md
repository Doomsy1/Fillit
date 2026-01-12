# Fillit - Project Context

## Project Overview

**Fillit** is a Windows 11 system-wide autocomplete tool powered by LLMs (Large Language Models). It integrates seamlessly into the operating system, allowing users to receive AI-generated text completions in any application (Notepad, browsers, code editors, etc.).

### Core Functionality
1.  **Trigger**: User presses a hotkey (default: `Ctrl+Space`).
2.  **Extraction**: The app extracts the current text from the focused input field using Windows UI Automation.
3.  **Generation**: The text is sent to the Groq API (using Llama 3 models) to generate a continuation.
4.  **Display**: A transparent overlay displays the suggestion as "ghost text" near the cursor.
5.  **Injection**: User accepts the suggestion (default: `Ctrl+Right`), and the app pastes it into the active field.

### Technology Stack
*   **Language**: Python 3.11+
*   **GUI Framework**: PySide6 / PyQt6 (for the overlay)
*   **LLM Provider**: Groq API (low latency)
*   **System Integration**:
    *   `uiautomation`: For reading text from UI controls.
    *   `pynput`: For global keyboard hooks.
    *   `pyautogui` / `pyperclip`: For text injection (clipboard simulation).

## Architecture

The project follows a modular structure within the `src/` directory:

*   **`src/main.py`**: The application entry point. It orchestrates the keyboard hook, overlay, and LLM communication.
*   **`src/config.py`**: Manages configuration, loading secrets from `.env` and defining defaults.
*   **`src/llm_client.py`**: Handles interactions with the Groq API.
*   **`src/text_extractor.py`**: Encapsulates logic for extracting text and bounding boxes from the focused window using `uiautomation`.
*   **`src/text_injector.py`**: Handles inserting the accepted text into the active application (via clipboard/paste).
*   **`src/keyboard_hook.py`**: Manages global hotkey detection.
*   **`src/overlay.py`**: Renders the visual suggestion overlay using Qt.

## Building and Running

### Prerequisites
*   Windows 11 (recommended) or Windows 10.
*   Python 3.11 or higher.
*   A Groq API key.

### Setup
1.  **Environment**: Create and activate a virtual environment (preferred tool: `uv`).
    ```powershell
    uv venv
    .venv\Scripts\activate
    ```
2.  **Dependencies**: Install required packages.
    ```powershell
    uv pip install -r requirements.txt
    ```
3.  **Configuration**:
    *   Create a `.env` file in the root directory (copy from `.env.example`).
    *   Set your `GROQ_API_KEY`.

### Execution
Run the application as a module (preferred tool: `py`):
```powershell
py -m src.main
```

## Development Conventions

*   **Tooling**: Use `uv` for virtual environment management and `py` (Python Launcher) for executing scripts.

*   **Code Style**: Follows standard Python PEP 8 conventions.
*   **Singletons**: Helper classes (`Config`, `LLMClient`, `TextExtractor`, `TextInjector`) are instantiated as singletons at the end of their respective modules.
*   **Error Handling**: Most system interactions (UI automation, API calls) are wrapped in try/except blocks to prevent crashing the main application loop.
*   **Threading**: LLM calls are performed in background threads to avoid freezing the UI/keyboard hook.
