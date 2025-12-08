"""
Interactive REPL Console

Provides a command-line interface for sending commands to Ableton Live.
"""

import asyncio
from typing import Optional
import aioconsole
import structlog


logger = structlog.get_logger()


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

    async def start(self):
        """Start the REPL"""
        self.running = True

        print("\n" + "=" * 60)
        print("ableton-cmd Interactive Console")
        print("=" * 60)
        print("Type 'help' for available commands, 'exit' to quit")
        print()

        while self.running:
            try:
                # Read command from user
                line = await aioconsole.ainput("ableton> ")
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
        print("\nSystem:")
        print("  help              - Show this help")
        print("  clear             - Clear screen")
        print("  exit, quit        - Exit REPL")
        print()
