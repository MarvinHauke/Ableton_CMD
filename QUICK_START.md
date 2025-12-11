# Quick Start Guide

Get started with ableton-cmd in 60 seconds!

## 🚀 Start the Server

```bash
python3 main.py
```

You'll see:
```
============================================================
ableton-cmd v0.1.0
A direct, programmatic API server for Ableton Live
============================================================

ableton>
```

## 🎹 Try These Commands

### 1. Test Connection
```
ableton> ping
✓ pong (123.45 µs)
```

### 2. Control Transport
```
ableton> play
✓ playing

ableton> stop
✓ stopped

ableton> tempo 140
✓ Tempo set to 140.0 BPM
```

### 3. Query Live Project (requires Ableton running)
```
ableton> live-tracks
Live tracks (8):
  0: Drums
  1: Bass
  2: Synth
  ...

ableton> live-track 0
Track 0: Drums
  Muted: False
  Devices (3):
    1. Simpler
    2. Compressor
    3. EQ Eight
  Clip slots: 8
```

### 4. Load and Query .als Files
```
ableton> load-ast ~/Music/Ableton/[TAB]
[Shows all your Ableton projects]

ableton> load-ast ~/Music/Ableton/MyProject/Project.als
✓ AST loaded: 1075 children

ableton> tracks
Found 40 tracks:
  0: Drums (regular)
  1: Bass (regular)
  2: Lead (regular)
  ...

ableton> clips
Found 217 clips:
  Intro (midi)
  Verse (midi)
  Chorus (audio)
  ...
```

## 💡 Pro Tips

### Use TAB Completion
- Type `l` + TAB to see all commands starting with 'l'
- Type `load-ast ~/` + TAB to browse your files
- Works everywhere!

### Use Shortcuts
```
p    = play
s    = stop
t    = toggle play/stop
lt   = live-tracks
lc   = live-clips
stat = status
```

### Check What's Available
```
ableton> help
[Shows all commands]

ableton> capabilities
[Shows all remote script methods]
```

## 🎯 Common Workflows

### Workflow 1: Explore a Saved Project
```bash
# Load a project file
ableton> load-ast ~/Music/Ableton/Projects/MyTrack.als

# See all tracks
ableton> tracks

# See all clips
ableton> clips

# See all devices
ableton> devices
```

### Workflow 2: Control Live Session
```bash
# Get current status
ableton> status

# List all tracks in running project
ableton> live-tracks

# Get detailed track info
ableton> live-track 0

# Start playback
ableton> play

# Set tempo
ableton> tempo 128
```

### Workflow 3: Compare Projects
```bash
# Terminal 1: Load first project
ableton> load-ast ~/Music/Ableton/Version1.als
ableton> tracks

# Terminal 2: Load second project
ableton> load-ast ~/Music/Ableton/Version2.als
ableton> tracks
```

## 🔧 Troubleshooting

**"Connection refused"**
- Make sure Ableton Live is running
- Check the remote script is installed

**"No AST loaded"**
- Use `load-ast` to load a .als file first
- Make sure the file path is correct

**TAB completion not working**
- Make sure you ran `uv sync` to install dependencies
- Try pressing TAB twice

## 📚 Next Steps

- Read [AST_TESTING_GUIDE.md](AST_TESTING_GUIDE.md) for comprehensive testing
- Read [AUTOCOMPLETE_GUIDE.md](AUTOCOMPLETE_GUIDE.md) for completion details
- Check [test_ast_integration.py](test_ast_integration.py) for examples
- Build your own plugins!

## 🎉 That's It!

You're ready to start exploring Ableton projects programmatically!

Type `help` in the REPL to see all available commands.
