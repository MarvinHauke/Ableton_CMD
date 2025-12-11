# Ableton CMD Documentation

Complete documentation for ableton-cmd - A direct, programmatic API server for Ableton Live.

## 📚 Documentation Index

### Getting Started

- **[Quick Start Guide](QUICK_START.md)** - Get up and running in 60 seconds
  - Basic commands and examples
  - TAB completion usage
  - Common workflows
  - Troubleshooting tips

### Feature Guides

- **[Autocompletion Guide](AUTOCOMPLETE_GUIDE.md)** - Master the TAB completion system
  - How to use command completion
  - Path completion for .als files
  - Keyboard shortcuts
  - Tips and tricks

- **[AST Testing Guide](AST_TESTING_GUIDE.md)** - Test and use the AST integration
  - File-based AST loading
  - Live AST querying via remote script
  - Python API examples
  - Complete command reference

## 🎯 What is Ableton CMD?

Ableton CMD is a Python-based API server that provides programmatic access to Ableton Live through:

1. **Remote Script** - Runs inside Ableton Live, provides JSON-RPC API
2. **Server** - Python server that connects to the remote script
3. **REPL** - Interactive command-line interface with autocompletion
4. **AST Integration** - Load and query Ableton Live set structure from .als files
5. **Plugin System** - Extensible architecture for custom functionality

## 🚀 Quick Links

### For Users

- [Quick Start](QUICK_START.md) - Start here!
- [REPL Commands](QUICK_START.md#-try-these-commands) - Common commands
- [Autocompletion](AUTOCOMPLETE_GUIDE.md) - Learn TAB completion

### For Developers

- [AST API](AST_TESTING_GUIDE.md#available-ast-commands) - AST query methods
- [Python API](AST_TESTING_GUIDE.md#python-api-abletonClient) - Client library reference
- [Testing](AST_TESTING_GUIDE.md#testing-options) - Run tests

## 📖 Core Concepts

### 1. Remote Script

The remote script runs inside Ableton Live and exposes Live's Python API via JSON-RPC over TCP.

**Location**: `src/ableton_remote_script/`

**Available Methods**:
- Transport: `play`, `stop`, `toggle_play`, `set_tempo`, `get_tempo`
- AST: `ast.get_tracks`, `ast.get_track`, `ast.get_clips`
- System: `ping`, `get_capabilities`, `get_version`

### 2. Server & Client

The Python server connects to the remote script and provides a high-level API.

**Location**: `src/ableton_cmd/`

**Key Components**:
- `server.py` - Main orchestrator
- `ableton/client.py` - Ableton Live connection
- `plugin/server.py` - Plugin system
- `ast/client.py` - AST query interface

### 3. AST Integration

Load and query Ableton Live set structure from .als files or running Live.

**Features**:
- Load .als files and build AST
- Query tracks, clips, devices, scenes
- Search by name or custom predicates
- Live queries via remote script

**Powered by**: [ableton-ast-core](https://github.com/your-org/ableton-ast-core)

### 4. Interactive REPL

Command-line interface with smart autocompletion.

**Features**:
- TAB completion for commands and paths
- Command aliases (e.g., `lt` for `live-tracks`)
- Helpful descriptions
- Path filtering (shows only .als files)

## 🔧 Architecture

```
┌─────────────────────────────────────────────┐
│         Ableton Live + Remote Script        │
│              (JSON-RPC Server)              │
└──────────────────┬──────────────────────────┘
                   │ TCP :9002
                   │
┌──────────────────▼──────────────────────────┐
│           Ableton CMD Server                │
│  ┌─────────────────────────────────────┐   │
│  │  AbletonClient (JSON-RPC Client)    │   │
│  └─────────────────────────────────────┘   │
│  ┌─────────────────────────────────────┐   │
│  │  ASTClient (ableton-ast-core)       │   │
│  └─────────────────────────────────────┘   │
│  ┌─────────────────────────────────────┐   │
│  │  Plugin Server (:9878)              │   │
│  └─────────────────────────────────────┘   │
└──────────────────┬──────────────────────────┘
                   │
    ┌──────────────┼──────────────┐
    │              │              │
    ▼              ▼              ▼
┌───────┐     ┌───────┐     ┌─────────┐
│ REPL  │     │Plugin │     │Hammerspoon│
│Console│     │  #1   │     │ Chooser  │
└───────┘     └───────┘     └─────────┘
```

## 📝 Examples

### Example 1: Transport Control

```bash
ableton> ping
✓ pong (145 µs)

ableton> play
✓ playing

ableton> tempo 140
✓ Tempo set to 140.0 BPM

ableton> status
Status: Playing
Tempo: 140.0 BPM
Time: 12.34s
```

### Example 2: Query Live Project

```bash
ableton> live-tracks
Live tracks (8):
  0: Drums
  1: Bass
  2: Synth
  ...

ableton> live-track 0
Track 0: Drums
  Devices (3):
    1. Simpler
    2. Compressor
    3. EQ Eight
  Clip slots: 8
```

### Example 3: Load .als File

```bash
ableton> load-ast ~/Music/Ableton/MyProject.als
✓ AST loaded: 1075 children

ableton> tracks
Found 40 tracks:
  0: Drums (regular)
  1: Bass (regular)
  ...

ableton> clips
Found 217 clips:
  Intro (midi)
  Verse (audio)
  ...
```

### Example 4: Python API

```python
import asyncio
from ableton_cmd.ableton.client import AbletonClient

async def main():
    client = AbletonClient(host="localhost", port=9002)
    await client.connect()

    # Control transport
    await client.play()
    tempo = await client.get_tempo()

    # Load AST
    ast = await client.load_ast_from_file("~/Music/Ableton/Project.als")
    tracks = await client.query_tracks()

    # Query Live
    result = await client.send_request("ast.get_tracks")

    await client.disconnect()

asyncio.run(main())
```

## 🛠️ Development

### Project Structure

```
ableton-cmd/
├── docs/                    # Documentation (you are here!)
├── src/
│   ├── ableton_cmd/
│   │   ├── ableton/        # Ableton client
│   │   ├── ast/            # AST client
│   │   ├── plugin/         # Plugin system
│   │   ├── repl/           # REPL console
│   │   └── server.py       # Main server
│   └── ableton_remote_script/  # Remote script for Live
├── test_*.py               # Test scripts
├── main.py                 # Entry point
└── pyproject.toml          # Dependencies
```

### Running Tests

```bash
# Test AST integration
python3 test_ast_integration.py

# Test autocompletion
python3 test_completion.py
python3 test_path_completion_detailed.py
```

### Dependencies

- `ableton-ast-core` - AST parsing library
- `prompt-toolkit` - Autocompletion
- `structlog` - Structured logging
- `pydantic` - Data validation
- `aioconsole` - Async console

## 🤝 Contributing

(Add contribution guidelines here when ready)

## 📄 License

(Add license information here)

## 🔗 Related Projects

- [ableton-ast-core](../ableton-ast-core/) - Shared AST library
- [Vimabl](../Vimabl/) - Real-time AST streaming server

## 📞 Support

- Check the [Quick Start Guide](QUICK_START.md) first
- Read the relevant feature guide
- Run the test scripts to verify setup

---

**Last Updated**: 2025-12-11
**Version**: 0.1.0
