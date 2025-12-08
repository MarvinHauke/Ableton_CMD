"""
Ableton CMD Remote Script

This script runs inside Ableton Live and provides a TCP server
for external control via the ableton-cmd tool.

Installation:
  Copy this directory to:
    macOS: ~/Music/Ableton/User Library/Remote Scripts/ableton_cmd_remote/
    Windows: %USERPROFILE%\\Documents\\Ableton\\User Library\\Remote Scripts\\ableton_cmd_remote\\

  Then activate in Ableton:
    Preferences → Link/Tempo/MIDI → Control Surface → Select "ableton_cmd_remote"
"""

import Live
from .tcp_server import TCPServer
from .command_handler import CommandHandler


class AbletonCmdRemote:
    """
    Main remote script class loaded by Ableton Live

    This provides a TCP server on port 9877 that receives commands
    from the external ableton-cmd server and executes them via the Live API.
    """

    def __init__(self, c_instance):
        """
        Initialize the remote script

        Args:
            c_instance: The C instance provided by Ableton Live
        """
        self.c_instance = c_instance
        self.song = c_instance.song()

        # Initialize command handler with Live API access
        self.command_handler = CommandHandler(self.song, self.c_instance)

        # Initialize and start TCP server on port 9002
        self.tcp_server = TCPServer(
            port=9002, command_handler=self.command_handler, log_func=self.log_message
        )
        self.tcp_server.start()

        self.log_message("Ableton CMD Remote Script initialized on port 9002")

    def disconnect(self):
        """Called when the script is unloaded"""
        self.log_message("Ableton CMD Remote Script disconnecting...")
        if hasattr(self, "tcp_server"):
            self.tcp_server.stop()

    def log_message(self, message):
        """Log a message to Ableton's Log.txt"""
        self.c_instance.log_message(f"[ableton-cmd] {message}")

    def show_message(self, message):
        """Show a message in Ableton's status bar"""
        self.c_instance.show_message(f"ableton-cmd: {message}")

    # Required methods for Ableton Live Control Surface
    def refresh_state(self):
        """Called when the song changes or when Ableton wants to refresh"""
        pass

    def update_display(self):
        """Called periodically for display updates"""
        pass

    def build_midi_map(self, midi_map_handle):
        """Called to build MIDI mappings (not used for TCP communication)"""
        pass

    def receive_midi(self, midi_bytes):
        """Called when MIDI data is received (not used for TCP communication)"""
        pass


def create_instance(c_instance):
    """
    Factory function called by Ableton Live to create the remote script instance

    Args:
        c_instance: The C instance provided by Ableton Live

    Returns:
        Instance of AbletonCmdRemote
    """
    return AbletonCmdRemote(c_instance)
