import sys
import subprocess
from mcp.server.fastmcp import FastMCP

# Create the FastMCP server
mcp = FastMCP("KeynoteServices")


@mcp.tool()
def open_keynote_and_create_slide() -> str:
    """Opens Keynote and creates a new blank slide in the current document."""
    applescript = '''
    tell application "Keynote"
        activate
        if (count of documents) = 0 then
            make new document with properties {document theme:theme "Basic White"}
            tell front document
                set current slide to slide 1
                try
                    tell current slide
                        set base slide to master slide "Blank"
                    end tell
                end try
            end tell
            return "Keynote opened and a blank document slide was created."
        else
            tell front document
                set newSlide to make new slide
                set current slide to newSlide
                try
                    set base slide of newSlide to master slide "Blank"
                end try
            end tell
            return "Blank slide added to the current document."
        end if
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip() or "Keynote opened and blank slide created."
    except Exception as e:
        return f"Failed to open Keynote: {e}"


@mcp.tool()
def clear_slide() -> str:
    """Deletes all content on the current slide. Use this to start fresh."""
    applescript = '''
    tell application "Keynote"
        tell front document
            tell current slide
                try
                    delete every iWork item
                end try
                try
                    delete every shape
                end try
                try
                    delete every text item
                end try
                try
                    delete every image
                end try
                try
                    delete every line
                end try
                try
                    delete every table
                end try
                try
                    delete every chart
                end try
                try
                    delete every movie
                end try
            end tell
        end tell
        return "Slide cleared."
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip() or "Slide cleared."
    except Exception as e:
        return f"Failed to clear slide: {e}"


@mcp.tool()
def draw_rectangle(
    x: int = 100,
    y: int = 100,
    width: int = 500,
    height: int = 250,
    fill_color: str = "white",
    border_color: str = "black",
    border_width: int = 3
) -> str:
    """
    Draws a rectangle on the current Keynote slide.

    Parameters:
    - x, y: position of the top-left corner of the rectangle (in points)
    - width, height: size of the rectangle (in points)
    - fill_color: color of the rectangle fill. Options: 'white', 'red', 'green', 'blue', 'yellow', 'orange', 'purple', 'pink', 'black'
    - border_color: color of the rectangle border. Same options as fill_color.
    - border_width: thickness of the border in points (default 3)
    """

    color_map = {
        "white":  "{65535, 65535, 65535}",
        "black":  "{0, 0, 0}",
        "red":    "{65535, 0, 0}",
        "green":  "{0, 65535, 0}",
        "blue":   "{0, 0, 65535}",
        "yellow": "{65535, 65535, 0}",
        "orange": "{65535, 32768, 0}",
        "purple": "{32768, 0, 65535}",
        "pink":   "{65535, 0, 32768}",
    }

    fill = color_map.get(fill_color.lower(), "{65535, 65535, 65535}")
    border = color_map.get(border_color.lower(), "{0, 0, 0}")

    applescript = f'''
    tell application "Keynote"
        tell front document
            tell current slide
                set myShape to make new shape
                set position of myShape to {{{x}, {y}}}
                set width of myShape to {width}
                set height of myShape to {height}
                set background color of myShape to {fill}
                set line color of myShape to {border}
                set line width of myShape to {border_width}
            end tell
        end tell
        return "Rectangle drawn."
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip() or "Rectangle drawn successfully."
    except Exception as e:
        return f"Failed to draw rectangle: {e}"


@mcp.tool()
def write_text_in_rectangle(
    text: str,
    font_size: int = 36,
    text_color: str = "red"
) -> str:
    """
    Writes text inside the first rectangle/shape on the current slide.
    Always call draw_rectangle before calling this.

    Parameters:
    - text: the text to write inside the rectangle
    - font_size: size of the text in points (default 36)
    - text_color: color of the text. Options: 'white', 'red', 'green', 'blue', 'yellow', 'orange', 'purple', 'pink', 'black'
    """

    color_map = {
        "white":  "{65535, 65535, 65535}",
        "black":  "{0, 0, 0}",
        "red":    "{65535, 0, 0}",
        "green":  "{0, 65535, 0}",
        "blue":   "{0, 0, 65535}",
        "yellow": "{65535, 65535, 0}",
        "orange": "{65535, 32768, 0}",
        "purple": "{32768, 0, 65535}",
        "pink":   "{65535, 0, 32768}",
    }

    color = color_map.get(text_color.lower(), "{65535, 0, 0}")

    applescript = f'''
    on run argv
        set slideText to item 1 of argv
        tell application "Keynote"
            tell front document
                tell current slide
                    if (count of shapes) > 0 then
                        tell first shape
                            set object text to slideText
                            set size of object text to {font_size}
                            set color of object text to {color}
                        end tell
                        return "Text written successfully."
                    else
                        return "No shape found. Please draw a rectangle first."
                    end if
                end tell
            end tell
        end tell
    end run
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", applescript, text],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip() or "Text written successfully."
    except Exception as e:
        return f"Failed to write text: {e}"


@mcp.tool()
def play_slideshow() -> str:
    """Starts the Keynote slideshow from the first slide."""
    applescript = '''
    tell application "Keynote"
        activate
        if (count of documents) > 0 then
            start the front document from the first slide
            return "Started slideshow."
        else
            return "No Keynote documents are open."
        end if
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Failed to start slideshow: {e}"


@mcp.tool()
def stop_slideshow() -> str:
    """Stops the currently playing Keynote slideshow."""
    applescript = '''
    tell application "Keynote"
        if playing is true then
            stop playing
            return "Slideshow stopped."
        else
            return "Slideshow is not currently playing."
        end if
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Failed to stop slideshow: {e}"


if __name__ == "__main__":
    print("Starting KeynoteServices MCP server...", file=sys.stderr)
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()
    else:
        mcp.run(transport="stdio")
