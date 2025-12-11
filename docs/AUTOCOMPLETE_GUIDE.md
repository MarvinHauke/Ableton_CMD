# REPL Autocompletion Guide

The ableton-cmd REPL now features intelligent autocompletion powered by `prompt-toolkit`!

## How to Use

### Command Completion

Press **TAB** to see available commands and their descriptions:

```
ableton> l[TAB]
load-ast    Load AST from .als file
load        Load AST from .als file (alias)
live-tracks Get all tracks from Live
lt          Get all tracks from Live (alias)
live-track  Get detailed track info
lti         Get detailed track info (alias)
live-clips  Get all clips from Live
lc          Get all clips from Live (alias)
```

Continue typing to filter:

```
ableton> live-[TAB]
live-tracks  Get all tracks from Live
live-track   Get detailed track info
live-clips   Get all clips from Live
```

### Path Completion for load-ast

The `load-ast` command has smart path completion:

```
ableton> load-ast /Users/[TAB]
/Users/pforsten/
/Users/Shared/

ableton> load-ast /Users/pforsten/Music/[TAB]
Ableton/
iTunes/
Logic/

ableton> load-ast /Users/pforsten/Music/Ableton/Projects/[TAB]
MyProject/
Demo.als
Finished.als
```

**Smart Features:**
- ✅ Only shows `.als` files and directories
- ✅ Expands `~` to home directory
- ✅ Tab through suggestions with arrow keys
- ✅ Works with spaces in filenames

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `TAB` | Show completions / cycle through options |
| `↑` / `↓` | Navigate completion menu |
| `Enter` | Select completion |
| `Esc` | Cancel completion |
| `Ctrl+C` | Clear current line |
| `Ctrl+D` | Exit REPL |

## Examples

### Example 1: Quick Command Access

```
ableton> p[TAB]
play  Start playback
ping  Test connection
p     Start playback (alias)

ableton> play[Enter]
✓ playing
```

### Example 2: Loading Project Files

```
ableton> load-ast ~/Music/Ableton/[TAB]
[Shows all .als files and directories]

ableton> load-ast ~/Music/Ableton/MyProject/Project.als[Enter]
✓ AST loaded: 1075 children

ableton> tracks[Enter]
Found 40 tracks:
  0: Drums (regular)
  1: Bass (regular)
  ...
```

### Example 3: Live Queries

```
ableton> lt[TAB]
lt          Get all tracks from Live (alias)
live-track  Get detailed track info

ableton> lt[Enter]
Live tracks (8):
  0: 1-Audio
  1: 2-MIDI
  ...

ableton> live-track 0[Enter]
Track 0: 1-Audio
  Muted: False
  Devices (2):
    1. Compressor
    2. EQ Eight
```

## Tips

1. **Use Short Aliases**: Most commands have short aliases (e.g., `lt` for `live-tracks`, `p` for `play`)

2. **Tab Early, Tab Often**: Press TAB even if you're not sure - the completion menu shows helpful descriptions

3. **Path Navigation**: Use TAB to explore the filesystem when looking for .als files

4. **Case Insensitive**: Commands are case-insensitive, but completions show the canonical form

5. **Command Discovery**: Press TAB with no input to see all available commands

## What's Autocompleted?

### ✅ Commands
- All transport commands: `play`, `stop`, `toggle`, `tempo`
- All info commands: `status`, `ping`, `capabilities`
- All AST commands: `load-ast`, `tracks`, `clips`, `devices`, `live-tracks`, etc.
- All system commands: `help`, `clear`, `exit`

### ✅ Paths
- File system paths for `load-ast` and `load` commands
- Filtered to show only `.als` files and directories
- Supports home directory expansion (`~/`)

### 🔜 Future Enhancements
- Track index completion for `live-track` command
- Recent file history
- Smart suggestions based on context
- Colored completion menu

## Troubleshooting

**Autocompletion not working?**
- Make sure `prompt-toolkit` is installed: `uv sync`
- Try pressing TAB twice if single TAB doesn't work
- Check that your terminal supports prompt-toolkit

**Path completion showing all files?**
- This is expected in directories without `.als` files
- Navigate to a directory with Ableton projects

**Completions showing weird formatting?**
- This happens in test environments
- Should look normal in actual REPL usage

## Technical Details

The autocompletion uses `prompt-toolkit`'s `Completer` API with:
- Custom `AbletonCompleter` class for context-aware completion
- `PathCompleter` for filesystem navigation
- File filtering to show only relevant files (`.als` and directories)
- Real-time completion as you type
