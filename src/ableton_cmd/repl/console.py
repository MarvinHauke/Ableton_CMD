"""
Interactive REPL Console

Provides a command-line interface for sending commands to Ableton Live.
"""

import asyncio
from typing import Optional
from pathlib import Path
import structlog

from prompt_toolkit import PromptSession
from prompt_toolkit.completion import Completer, Completion, PathCompleter, merge_completers
from prompt_toolkit.patch_stdout import patch_stdout


logger = structlog.get_logger()


class AbletonCompleter(Completer):
    """Custom completer for Ableton REPL commands"""

    def __init__(self):
        self.commands = {
            # Transport
            'play': 'Start playback',
            'p': 'Start playback (alias)',
            'stop': 'Stop playback',
            's': 'Stop playback (alias)',
            'toggle': 'Toggle play/stop',
            't': 'Toggle play/stop (alias)',
            # Tempo
            'tempo': 'Show/set tempo',
            'bpm': 'Show/set tempo (alias)',
            # Info
            'status': 'Show transport status',
            'stat': 'Show transport status (alias)',
            'ping': 'Test connection',
            'capabilities': 'List available methods',
            'caps': 'List available methods (alias)',
            # AST - File-based
            'load-ast': 'Load AST from .als file',
            'load': 'Load AST from .als file (alias)',
            'tracks': 'Query tracks from loaded AST',
            'clips': 'Query clips from loaded AST',
            'devices': 'Query devices from loaded AST',
            # AST - Live
            'live-tracks': 'Get all tracks from Live',
            'lt': 'Get all tracks from Live (alias)',
            'live-track': 'Get detailed track info',
            'lti': 'Get detailed track info (alias)',
            'live-clips': 'Get all clips from Live',
            'lc': 'Get all clips from Live (alias)',
            # System
            'help': 'Show help',
            'clear': 'Clear screen',
            'exit': 'Exit REPL',
            'quit': 'Exit REPL',
        }
        self.path_completer = PathCompleter(
            only_directories=False,
            expanduser=True,
            file_filter=lambda filename: filename.endswith('.als') or Path(filename).is_dir()
        )

    def get_completions(self, document, complete_event):
        text = document.text_before_cursor
        words = text.split()

        # If we're at the start or completing the first word, suggest commands
        if len(words) == 0 or (len(words) == 1 and not text.endswith(' ')):
            word = words[0] if words else ''
            for cmd, description in self.commands.items():
                if cmd.startswith(word.lower()):
                    yield Completion(
                        cmd,
                        start_position=-len(word),
                        display_meta=description
                    )

        # If we're completing arguments for load-ast or load, use path completion
        elif len(words) >= 1 and words[0].lower() in ('load-ast', 'load'):
            # Extract the path portion after the command
            # Find where the command ends
            command = words[0]
            command_end = text.find(command) + len(command)
            path_text = text[command_end:].lstrip()

            # Create a new document with just the path
            from prompt_toolkit.document import Document
            path_document = Document(path_text, len(path_text))

            # Get completions from path completer
            for completion in self.path_completer.get_completions(path_document, complete_event):
                yield completion


class REPLConsole:
    """
    Interactive REPL for ableton-cmd

    Allows users to type commands directly in the console.
    """

    def __init__(self, ableton_client):
        """
        Initialize the REPL

        Args:
            ableton_client: AbletonClient instance
        """
        self.ableton_client = ableton_client
        self.running = False
        self.session = PromptSession(completer=AbletonCompleter())

    async def start(self):
        """Start the REPL"""
        self.running = True

        print("\n" + "=" * 60)
        print("ableton-cmd Interactive Console")
        print("=" * 60)
        print("Type 'help' for available commands, 'exit' to quit")
        print("Press TAB for autocompletion")
        print()

        with patch_stdout():
            while self.running:
                try:
                    # Read command from user with autocompletion
                    line = await self.session.prompt_async("ableton> ")
                    line = line.strip()

                    if not line:
                        continue

                    # Process command
                    await self._process_command(line)

                except EOFError:
                    # Ctrl+D pressed
                    break
                except KeyboardInterrupt:
                    # Ctrl+C pressed
                    print("\nUse 'exit' to quit")
                except Exception as e:
                    logger.error("REPL error", error=str(e))
                    print(f"✗ Error: {e}")

        print("\nREPL stopped")

    def stop(self):
        """Stop the REPL"""
        self.running = False

    async def _process_command(self, line: str):
        """
        Process a command line

        Args:
            line: Command line input
        """
        parts = line.split()
        if not parts:
            return

        command = parts[0].lower()
        args = parts[1:]

        # Built-in commands
        if command == "exit" or command == "quit":
            self.running = False
            return

        if command == "help":
            self._show_help()
            return

        if command == "clear":
            print("\033[2J\033[H")  # Clear screen
            return

        # Transport commands
        if command == "play" or command == "p":
            result = await self.ableton_client.play()
            print(f"✓ {result['status']}")
            return

        if command == "stop" or command == "s":
            result = await self.ableton_client.stop()
            print(f"✓ {result['status']}")
            return

        if command == "toggle" or command == "t":
            result = await self.ableton_client.toggle_play()
            print(f"✓ {result['status']}")
            return

        # Tempo commands
        if command == "tempo" or command == "bpm":
            if args:
                # Set tempo
                try:
                    tempo = float(args[0])
                    result = await self.ableton_client.set_tempo(tempo)
                    print(f"✓ Tempo set to {result:.1f} BPM")
                except ValueError:
                    print("✗ Invalid tempo value")
            else:
                # Get tempo
                tempo = await self.ableton_client.get_tempo()
                print(f"Tempo: {tempo:.1f} BPM")
            return

        # Status command
        if command == "status" or command == "stat":
            state = await self.ableton_client.get_transport_state()
            status = "Playing" if state["playing"] else "Stopped"
            recording = " [REC]" if state["recording"] else ""
            loop = " [LOOP]" if state["loop"] else ""
            metro = " [METRO]" if state["metronome"] else ""

            print(f"Status: {status}{recording}{loop}{metro}")
            print(f"Tempo: {state['tempo']:.1f} BPM")
            print(f"Time: {state['current_song_time']:.2f}s")
            return

        # Ping command
        if command == "ping":
            import time
            start = time.perf_counter()
            result = await self.ableton_client.ping()
            end = time.perf_counter()

            latency_ms = (end - start) * 1000
            latency_us = (end - start) * 1_000_000

            if latency_ms < 1:
                print(f"✓ {result['message']} ({latency_us:.0f} µs)")
            else:
                print(f"✓ {result['message']} ({latency_ms:.2f} ms)")
            return

        # Capabilities command
        if command == "capabilities" or command == "caps":
            result = await self.ableton_client.get_capabilities()
            print(f"Available methods ({len(result['methods'])}):")
            for method in sorted(result['methods']):
                print(f"  - {method}")
            return

        # AST commands - file-based
        if command == "load-ast" or command == "load":
            if not args:
                print("✗ Usage: load-ast <path-to-als-file>")
                return
            als_path = " ".join(args)
            try:
                ast = await self.ableton_client.load_ast_from_file(als_path)
                print(f"✓ AST loaded: {len(ast.children)} children")
            except FileNotFoundError:
                print(f"✗ File not found: {als_path}")
            except Exception as e:
                print(f"✗ Error loading AST: {e}")
            return

        if command == "query-tracks" or command == "tracks":
            try:
                tracks = await self.ableton_client.query_tracks()
                print(f"Found {len(tracks)} tracks:")
                for track in tracks[:20]:
                    track_type = track.attributes.get('type', 'regular')
                    print(f"  {track.attributes.get('index')}: {track.attributes.get('name')} ({track_type})")
                if len(tracks) > 20:
                    print(f"  ... and {len(tracks) - 20} more (use 'query-tracks-all' to see all)")
            except ValueError as e:
                print(f"✗ {e}")
            except Exception as e:
                print(f"✗ Error: {e}")
            return

        if command == "query-clips" or command == "clips":
            try:
                clips = await self.ableton_client.query_clips()
                print(f"Found {len(clips)} clips:")
                for clip in clips[:20]:
                    name = clip.attributes.get('name', '[Empty]')
                    clip_type = clip.attributes.get('clip_type', 'unknown')
                    print(f"  {name} ({clip_type})")
                if len(clips) > 20:
                    print(f"  ... and {len(clips) - 20} more")
            except ValueError as e:
                print(f"✗ {e}")
            except Exception as e:
                print(f"✗ Error: {e}")
            return

        if command == "query-devices" or command == "devices":
            try:
                devices = await self.ableton_client.query_devices()
                print(f"Found {len(devices)} devices:")
                for device in devices[:20]:
                    name = device.attributes.get('name', 'Unknown')
                    device_type = device.attributes.get('device_type', 'unknown')
                    print(f"  {name} ({device_type})")
                if len(devices) > 20:
                    print(f"  ... and {len(devices) - 20} more")
            except ValueError as e:
                print(f"✗ {e}")
            except Exception as e:
                print(f"✗ Error: {e}")
            return

        # AST commands - remote script (live queries)
        if command == "live-tracks" or command == "lt":
            try:
                result = await self.ableton_client.send_request("ast.get_tracks")
                tracks = result.get('tracks', [])
                print(f"Live tracks ({len(tracks)}):")
                for track in tracks:
                    muted = " [M]" if track['is_muted'] else ""
                    soloed = " [S]" if track['is_soloed'] else ""
                    print(f"  {track['index']}: {track['name']}{muted}{soloed}")
            except Exception as e:
                print(f"✗ Error: {e}")
            return

        if command == "live-track" or command == "lti":
            if not args:
                print("✗ Usage: live-track <track-index>")
                return
            try:
                track_index = int(args[0])
                result = await self.ableton_client.send_request("ast.get_track", {"track_index": track_index})
                print(f"Track {result['index']}: {result['name']}")
                print(f"  Muted: {result['is_muted']}")
                print(f"  Soloed: {result['is_soloed']}")
                print(f"  Devices ({len(result['devices'])}):")
                for i, device in enumerate(result['devices'], 1):
                    print(f"    {i}. {device}")
                print(f"  Clip slots: {result['clip_slots']}")
            except ValueError:
                print("✗ Invalid track index")
            except Exception as e:
                print(f"✗ Error: {e}")
            return

        if command == "live-clips" or command == "lc":
            try:
                result = await self.ableton_client.send_request("ast.get_clips")
                clips = result.get('clips', [])
                print(f"Live clips ({len(clips)}):")
                for clip in clips[:30]:
                    playing = " [▶]" if clip['is_playing'] else ""
                    print(f"  [{clip['track_index']},{clip['scene_index']}] {clip['name']}{playing} ({clip['length']:.1f} bars)")
                if len(clips) > 30:
                    print(f"  ... and {len(clips) - 30} more")
            except Exception as e:
                print(f"✗ Error: {e}")
            return

        # Unknown command
        print(f"✗ Unknown command: {command}")
        print("Type 'help' for available commands")

    def _show_help(self):
        """Show help text"""
        print("\nAvailable Commands:")
        print("\nTransport:")
        print("  play, p           - Start playback")
        print("  stop, s           - Stop playback")
        print("  toggle, t         - Toggle play/stop")
        print("\nTempo:")
        print("  tempo             - Show current tempo")
        print("  tempo <bpm>       - Set tempo (e.g., 'tempo 140')")
        print("  bpm               - Alias for tempo")
        print("\nInfo:")
        print("  status, stat      - Show transport status")
        print("  ping              - Test connection")
        print("  capabilities      - List all available methods")
        print("\nAST - File-based (load .als files):")
        print("  load-ast <path>   - Load AST from .als file")
        print("  tracks            - Query all tracks from loaded AST")
        print("  clips             - Query all clips from loaded AST")
        print("  devices           - Query all devices from loaded AST")
        print("\nAST - Live (query running Ableton):")
        print("  live-tracks, lt   - Get all tracks from Live")
        print("  live-track <idx>  - Get detailed track info")
        print("  live-clips, lc    - Get all clips from Live")
        print("\nSystem:")
        print("  help              - Show this help")
        print("  clear             - Clear screen")
        print("  exit, quit        - Exit REPL")
        print()
