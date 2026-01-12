# Fillit

A Windows 11 system-wide autocomplete tool powered by LLMs. Type in any application, trigger a completion, and see AI-generated suggestions appear as ghost text.

## Features

- **System-wide**: Works in any Windows application (Notepad, browsers, editors, etc.)
- **Fast**: Uses Groq API with Llama 3 8B for ultra-low latency (~300ms)
- **Non-intrusive**: Suggestions appear as subtle gray ghost text
- **Simple hotkeys**: Easy keyboard shortcuts to trigger, accept, or dismiss

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/Fillit.git
   cd Fillit
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your API key**
   - Copy `.env.example` to `.env`
   - Get a free API key from [Groq Console](https://console.groq.com/)
   - Add your key to `.env`:
     ```
     GROQ_API_KEY=your_key_here
     ```

## Usage

Run the application:

```bash
python -m src.main
```

### Hotkeys

| Hotkey | Action |
|--------|--------|
| `Ctrl+Space` | Trigger autocomplete |
| `Ctrl+Right Arrow` | Accept suggestion |
| `Escape` | Dismiss suggestion |

### How to use

1. Open any application with a text input (Notepad, browser, etc.)
2. Type some text
3. Press `Ctrl+Space` to request a completion
4. A gray suggestion will appear near your cursor
5. Press `Ctrl+Right Arrow` to insert the suggestion, or `Escape` to dismiss

## Configuration

Edit `src/config.py` to customize:

- LLM model and parameters
- Hotkey bindings
- Overlay appearance (font, color, opacity)

## Requirements

- Windows 11 (Windows 10 may work but is untested)
- Python 3.11+
- Groq API key (free tier available)

## Troubleshooting

### "GROQ_API_KEY is not set"
Make sure you've created a `.env` file with your API key.

### Suggestions don't appear
Some applications may have restricted UI Automation access. Try testing in Notepad first.

### Overlay appears in wrong position
The overlay tries to position itself near the focused text box. If positioning is off, it will fall back to a default position.

## License

MIT
