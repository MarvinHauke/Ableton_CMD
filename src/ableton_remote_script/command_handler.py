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
            # AST query methods
            "ast.get_tracks": self._ast_get_tracks,
            "ast.get_track": self._ast_get_track,
            "ast.get_clips": self._ast_get_clips,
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

    # AST query methods

    def _ast_get_tracks(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get all track names and basic info"""
        tracks = []
        for i, track in enumerate(self.song.tracks):
            tracks.append({
                "index": i,
                "name": str(track.name),
                "color": track.color_index if hasattr(track, 'color_index') else None,
                "is_muted": bool(track.mute),
                "is_soloed": bool(track.solo),
                "has_midi_input": bool(track.has_midi_input),
                "has_audio_input": bool(track.has_audio_input),
            })
        return {"tracks": tracks}

    def _ast_get_track(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed info for specific track"""
        track_index = params.get("track_index")
        if track_index is None:
            raise ValueError("Missing required parameter: track_index")

        track_index = int(track_index)

        if track_index < 0 or track_index >= len(self.song.tracks):
            raise ValueError(f"Invalid track index: {track_index}")

        track = self.song.tracks[track_index]
        return {
            "index": track_index,
            "name": str(track.name),
            "color": track.color_index if hasattr(track, 'color_index') else None,
            "is_muted": bool(track.mute),
            "is_soloed": bool(track.solo),
            "devices": [str(d.name) for d in track.devices],
            "clip_slots": len(track.clip_slots),
        }

    def _ast_get_clips(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get all clips in the session"""
        clips = []
        for track_idx, track in enumerate(self.song.tracks):
            for scene_idx, clip_slot in enumerate(track.clip_slots):
                if clip_slot.has_clip:
                    clip = clip_slot.clip
                    clips.append({
                        "track_index": track_idx,
                        "scene_index": scene_idx,
                        "name": str(clip.name),
                        "length": float(clip.length),
                        "is_playing": bool(clip.is_playing),
                    })
        return {"clips": clips}
