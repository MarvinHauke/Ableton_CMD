"""
Command Handler for Ableton Live API

Executes commands received via TCP and translates them to Live API calls.
"""

from typing import Any, Dict


class CommandHandler:
    """
    Handles command execution via Ableton's Live API

    Maps JSON-RPC method names to Live API calls and executes them.
    """

    def __init__(self, song, c_instance):
        """
        Initialize the command handler

        Args:
            song: Live.Song.Song instance
            c_instance: The C instance provided by Ableton Live
        """
        self.song = song
        self.c_instance = c_instance

        # Map of method names to handler functions
        self.handlers = {
            # System methods
            "system.ping": self._ping,
            "system.get_version": self._get_version,
            "system.get_capabilities": self._get_capabilities,
            # Transport methods
            "transport.play": self._transport_play,
            "transport.stop": self._transport_stop,
            "transport.toggle_play": self._transport_toggle_play,
            "transport.get_tempo": self._transport_get_tempo,
            "transport.set_tempo": self._transport_set_tempo,
            "transport.get_state": self._transport_get_state,
        }

    def execute(self, method: str, params: Dict[str, Any]) -> Any:
        """
        Execute a command

        Args:
            method: The method name (e.g., "transport.play")
            params: Parameters for the method

        Returns:
            Result of the command execution

        Raises:
            ValueError: If method is not found
            Exception: If execution fails
        """
        handler = self.handlers.get(method)

        if not handler:
            raise ValueError(f"Method not found: {method}")

        # Execute the handler with params
        return handler(params)

    # System methods

    def _ping(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Health check"""
        return {"status": "ok", "message": "pong"}

    def _get_version(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Get ableton-cmd remote script version"""
        return {"version": "0.1.0", "api_version": "1.0"}

    def _get_capabilities(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List all available methods"""
        return {
            "methods": list(self.handlers.keys()),
            "version": "0.1.0",
        }

    # Transport methods

    def _transport_play(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Start playback"""
        if not self.song.is_playing:
            self.song.start_playing()
        return {"status": "playing"}

    def _transport_stop(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Stop playback"""
        if self.song.is_playing:
            self.song.stop_playing()
        return {"status": "stopped"}

    def _transport_toggle_play(self, params: Dict[str, Any]) -> Dict[str, str]:
        """Toggle play/stop"""
        if self.song.is_playing:
            self.song.stop_playing()
            return {"status": "stopped"}
        else:
            self.song.start_playing()
            return {"status": "playing"}

    def _transport_get_tempo(self, params: Dict[str, Any]) -> Dict[str, float]:
        """Get current tempo"""
        return {"tempo": float(self.song.tempo)}

    def _transport_set_tempo(self, params: Dict[str, Any]) -> Dict[str, float]:
        """
        Set tempo

        Args:
            params: Must contain "tempo" key with desired BPM value

        Returns:
            Dict with new tempo value
        """
        tempo = params.get("tempo")
        if tempo is None:
            raise ValueError("Missing required parameter: tempo")

        tempo = float(tempo)

        # Validate tempo range (Ableton supports 20-999 BPM)
        if not (20.0 <= tempo <= 999.0):
            raise ValueError(f"Tempo must be between 20 and 999 BPM, got {tempo}")

        self.song.tempo = tempo
        return {"tempo": float(self.song.tempo)}

    def _transport_get_state(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get current transport state"""
        return {
            "playing": bool(self.song.is_playing),
            "recording": bool(self.song.session_record),
            "tempo": float(self.song.tempo),
            "current_song_time": float(self.song.current_song_time),
            "loop": bool(self.song.loop),
            "metronome": bool(self.song.metronome),
        }
