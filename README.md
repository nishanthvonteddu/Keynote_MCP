# Keynote MCP – AI-Powered Keynote Automation

A basic **Model Context Protocol (MCP)** implementation that lets you control Apple Keynote from the command line using natural language, powered by Google's Gemini AI.

> **Note:** This is a foundational MCP project. More tools and functionalities will be added in future updates.

---

## What It Does

You type text → Gemini AI orchestrates a series of MCP tool calls → a new Keynote slide is created with your text inside a styled rectangle — all automatically.

### Available Tools

| Tool | Description |
|------|-------------|
| `open_keynote_and_create_slide` | Opens Keynote and creates a new blank slide |
| `clear_slide` | Removes all content from the current slide |
| `draw_rectangle` | Draws a rectangle with customizable position, size, fill color, and border |
| `write_text_in_rectangle` | Writes text inside the first shape on the current slide |
| `play_slideshow` | Starts the slideshow from the first slide |
| `stop_slideshow` | Stops the currently playing slideshow |

---

## Architecture

```
┌──────────────┐       stdio        ┌───────────────────┐       AppleScript       ┌─────────┐
│   client.py  │  ◄──────────────►  │  kenote_server.py │  ──────────────────────► │ Keynote │
│  (Gemini AI) │       MCP          │   (FastMCP)       │       subprocess         │  (App)  │
└──────────────┘                    └───────────────────┘                          └─────────┘
```

- **`client.py`** — MCP client that connects to the server, sends user input to Gemini, and executes the tool calls Gemini decides on. Falls back to a local workflow if the Gemini API quota is exhausted.
- **`kenote_server.py`** — MCP server built with `FastMCP` that exposes Keynote automation tools via AppleScript.

---

## Requirements

- **macOS** (Keynote + AppleScript are Mac-only)
- **Python 3.10+**
- **Apple Keynote** installed
- **Google Gemini API key**

---

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/nishanthvonteddu/Keynote_MCP.git
cd Keynote_MCP
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```
gemini_api=YOUR_GEMINI_API_KEY_HERE
```

You can get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).

---

## Usage

Run the client — it will automatically start the MCP server in the background:

```bash
python client.py
```

Then just type any text and press Enter. A new Keynote slide will be created with your text displayed inside a styled rectangle.

```
Text for new slide: Hello World
  -> Agent calling: open_keynote_and_create_slide({})
     Keynote opened and blank slide created.
  -> Agent calling: clear_slide({})
     Slide cleared.
  -> Agent calling: draw_rectangle({'fill_color': 'white', 'border_color': 'black', 'border_width': 3})
     Rectangle drawn successfully.
  -> Agent calling: write_text_in_rectangle({'text': 'Hello World', 'text_color': 'red'})
     Text written successfully.
```

Type `exit` or `quit` to stop.

---

## Future Enhancements

This is a basic MCP implementation. Planned improvements include:

- 🖼️ Image insertion and manipulation on slides
- 🎨 More shape types (circles, arrows, lines)
- 📊 Chart and table generation
- 🔤 Advanced text formatting (fonts, alignment, multi-text-box layouts)
- 📄 Multi-slide presentation generation from a single prompt
- 💾 Export presentations to PDF / PPTX
- 🎬 Slide transition and animation controls

---

## License

This project is open source. Feel free to fork and contribute.
