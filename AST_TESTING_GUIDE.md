# AST Testing Guide

This guide shows you how to test the ableton-ast-core integration with Ableton_CMD.

## Prerequisites

1. ✅ Ableton Live is running
2. ✅ Remote script is installed in Ableton Live
3. ✅ Server is running (`python3 main.py`)

## Testing Options

### Option 1: Automated Test Script

Run the comprehensive test suite:

```bash
python3 test_ast_integration.py
```

This will:
- ✅ Test file-based AST loading (from .als files)
- ✅ Test remote script AST queries (from running Ableton)
- 📊 Show detailed results for tracks, clips, and devices

### Option 2: Interactive REPL Commands

The REPL now has AST commands built-in! Just type commands directly:

#### File-Based AST Commands

Load a .als file and query it:

```
ableton> load-ast /path/to/your/project.als
✓ AST loaded: 1075 children

ableton> tracks
Found 40 tracks:
  0: Length (regular)
  1: Aisles (regular)
  2: Sub 37 MIDI (regular)
  ...

ableton> clips
Found 217 clips:
  [Empty] (midi)
  [Empty] (midi)
  ...

ableton> devices
Found 99 devices:
  Aisles | Venn (audio_effect)
  Ext. Instrument (instrument)
  ...
```

#### Live AST Commands

Query the currently running Ableton Live project:

```
ableton> live-tracks
Live tracks (8):
  0: 1-Audio
  1: 2-MIDI
  2: 3-MIDI
  ...

ableton> live-track 0
Track 0: 1-Audio
  Muted: False
  Soloed: False
  Devices (2):
    1. Compressor
    2. EQ Eight
  Clip slots: 8

ableton> live-clips
Live clips (12):
  [0,0] Drums [▶] (4.0 bars)
  [1,1] Bass (8.0 bars)
  ...
```

### Option 3: Python Script

Create your own test script:

```python
import asyncio
from ableton_cmd.ableton.client import AbletonClient

async def test():
    client = AbletonClient(host="localhost", port=9002)
    await client.connect()

    # Query Live
    result = await client.send_request("ast.get_tracks")
    print(f"Found {len(result['tracks'])} tracks")

    # Load .als file
    ast = await client.load_ast_from_file("/path/to/project.als")
    tracks = await client.query_tracks()
    print(f"AST has {len(tracks)} tracks")

    await client.disconnect()

asyncio.run(test())
```

## Available AST Commands

### REPL Commands

| Command | Description |
|---------|-------------|
| `load-ast <path>` | Load AST from .als file |
| `tracks` | Query tracks from loaded AST |
| `clips` | Query clips from loaded AST |
| `devices` | Query devices from loaded AST |
| `live-tracks` (or `lt`) | Get all tracks from running Ableton |
| `live-track <idx>` | Get detailed info for specific track |
| `live-clips` (or `lc`) | Get all clips from running Ableton |

### Python API (AbletonClient)

**File-based AST:**
- `await client.load_ast_from_file(path)` - Load .als file
- `await client.query_tracks()` - Get all tracks
- `await client.query_clips()` - Get all clips
- `await client.query_devices()` - Get all devices
- `await client.query_scenes()` - Get all scenes
- `await client.find_track_by_name(name)` - Search by name

**Live AST (via remote script):**
- `await client.send_request("ast.get_tracks")` - Get Live tracks
- `await client.send_request("ast.get_track", {"track_index": 0})` - Get track details
- `await client.send_request("ast.get_clips")` - Get Live clips

## Example Test Session

```bash
# Terminal 1: Start the server
python3 main.py

# Terminal 2: Run automated tests
python3 test_ast_integration.py

# Or use the REPL (in Terminal 1):
ableton> help
ableton> ping
ableton> live-tracks
ableton> live-track 0
ableton> load-ast /Users/you/Music/Ableton/Projects/MyProject.als
ableton> tracks
ableton> clips
```

## Troubleshooting

**"Connection refused" error:**
- Make sure Ableton Live is running
- Check that the remote script is installed and active
- Verify the server is connected (look for "Connected to Ableton Live" in logs)

**"No AST loaded" error:**
- You need to load an AST first with `load-ast <path>`
- Or the file path might be incorrect

**"Method not found: ast.get_tracks":**
- The remote script might not be properly installed
- Try restarting Ableton Live

## Next Steps

Once testing is complete, you can:
1. Build plugins that use the AST API
2. Integrate with Hammerspoon chooser
3. Set up real-time event streaming (Phase 4)
