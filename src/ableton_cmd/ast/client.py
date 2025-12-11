"""
AST Client for ableton_cmd

Provides AST querying capabilities by loading .als files or
requesting data from Ableton via the remote script.
"""

import asyncio
from pathlib import Path
from typing import Optional, Callable, List

from ableton_ast.ast import ProjectNode, ASTNode, NodeType, TrackNode, DeviceNode, ClipSlotNode, ClipNode, SceneNode, FileRefNode, MixerNode
from ableton_ast.parser import ASTBuilder, XMLLoader
from ableton_ast.query import ASTQuery
import uuid


class ASTClient:
    """Client for querying Ableton Live set structure."""

    def __init__(self, ableton_client=None):
        """
        Initialize the AST client.

        Args:
            ableton_client: Optional reference to the main Ableton client
        """
        self.ableton_client = ableton_client
        self._current_ast: Optional[ProjectNode] = None
        self._query: Optional[ASTQuery] = None

    async def load_from_file(self, als_path: Path | str) -> ProjectNode:
        """
        Parse .als file to AST.

        Args:
            als_path: Path to the .als file

        Returns:
            ProjectNode root of the AST

        Raises:
            FileNotFoundError: If the .als file doesn't exist
            Exception: If parsing fails
        """
        if isinstance(als_path, str):
            als_path = Path(als_path)

        if not als_path.exists():
            raise FileNotFoundError(f"File not found: {als_path}")

        # Load and parse the .als file
        xml_tree = XMLLoader.load(als_path)
        builder = ASTBuilder()
        raw_ast = builder.build(xml_tree)

        # Convert raw dict to ProjectNode
        self._current_ast = self._build_node_tree(raw_ast)

        # Initialize query interface
        self._query = ASTQuery(self._current_ast)

        return self._current_ast

    async def load_from_live(self) -> ProjectNode:
        """
        Get AST from running Ableton Live.

        This requires remote script support and will be implemented in Phase 4.

        Raises:
            NotImplementedError: This feature is not yet implemented
        """
        raise NotImplementedError(
            "Live AST extraction not yet supported. "
            "Use load_from_file() to load from .als files."
        )

    def find_track(self, track_id: str) -> Optional[ASTNode]:
        """
        Find track by ID.

        Args:
            track_id: ID of the track to find

        Returns:
            Track node or None if not found

        Raises:
            ValueError: If no AST is loaded
        """
        self._ensure_loaded()
        return self._query.find_by_id(track_id)

    def get_all_tracks(self) -> List[ASTNode]:
        """
        Get all tracks.

        Returns:
            List of track nodes

        Raises:
            ValueError: If no AST is loaded
        """
        self._ensure_loaded()
        return self._query.find_tracks()

    def get_all_clips(self) -> List[ASTNode]:
        """
        Get all clips.

        Returns:
            List of clip nodes

        Raises:
            ValueError: If no AST is loaded
        """
        self._ensure_loaded()
        return self._query.find_clips()

    def get_all_devices(self) -> List[ASTNode]:
        """
        Get all devices.

        Returns:
            List of device nodes

        Raises:
            ValueError: If no AST is loaded
        """
        self._ensure_loaded()
        return self._query.find_devices()

    def get_all_scenes(self) -> List[ASTNode]:
        """
        Get all scenes.

        Returns:
            List of scene nodes

        Raises:
            ValueError: If no AST is loaded
        """
        self._ensure_loaded()
        return self._query.find_scenes()

    def find_by_name(self, name: str, node_type: Optional[NodeType | str] = None) -> List[ASTNode]:
        """
        Find nodes by name.

        Args:
            name: Name to search for
            node_type: Optional node type to filter by

        Returns:
            List of matching nodes

        Raises:
            ValueError: If no AST is loaded
        """
        self._ensure_loaded()
        if isinstance(node_type, str):
            node_type = NodeType(node_type)
        return self._query.find_by_name(name, node_type)

    def query(self, predicate: Callable[[ASTNode], bool]) -> List[ASTNode]:
        """
        Custom query with predicate function.

        Args:
            predicate: Function that takes a node and returns True if it matches

        Returns:
            List of matching nodes

        Raises:
            ValueError: If no AST is loaded

        Example:
            # Find all muted tracks
            muted_tracks = client.query(
                lambda n: n.node_type == NodeType.TRACK and n.attributes.get('is_muted')
            )
        """
        self._ensure_loaded()
        return self._query.query(predicate)

    def get_current_ast(self) -> Optional[ProjectNode]:
        """
        Get the currently loaded AST.

        Returns:
            Current AST root or None if not loaded
        """
        return self._current_ast

    def is_loaded(self) -> bool:
        """
        Check if an AST is currently loaded.

        Returns:
            True if AST is loaded, False otherwise
        """
        return self._current_ast is not None

    def _ensure_loaded(self) -> None:
        """
        Ensure an AST is loaded.

        Raises:
            ValueError: If no AST is loaded
        """
        if not self.is_loaded():
            raise ValueError(
                "No AST loaded. Call load_from_file() first."
            )

    def _build_node_tree(self, raw_ast: dict) -> ProjectNode:
        """
        Convert raw dictionary AST to structured node objects.

        Args:
            raw_ast: Raw dictionary from ASTBuilder.build()

        Returns:
            ProjectNode root
        """
        project = ProjectNode(id="project")

        # Add tracks with devices, clip slots, and clips
        for track_data in raw_ast.get("tracks", []):
            track_node = TrackNode(
                name=track_data["name"],
                index=track_data["index"],
                id=f"track_{track_data['index']}"
            )

            # Set track type (regular, return, or master)
            if track_data.get("type") is not None:
                track_node.attributes["type"] = track_data["type"]

            # Set color if available
            if track_data.get("color") is not None:
                track_node.attributes["color"] = track_data["color"]

            # Add devices
            for device_idx, device_data in enumerate(track_data.get("devices", [])):
                device_node = DeviceNode(
                    name=device_data.get("name", "Unknown"),
                    device_type=device_data.get("type", "audio_effect"),
                    id=f"track_{track_data['index']}_device_{device_idx}"
                )
                device_node.attributes['is_enabled'] = device_data.get("is_enabled", True)
                device_node.attributes['plugin_info'] = device_data.get("plugin_info", {})
                device_node.attributes['parameters'] = device_data.get("parameters", [])

                track_node.add_child(device_node)

            # Add clip slots
            for slot_data in track_data.get("clip_slots", []):
                scene_idx = slot_data["scene_index"]
                clip_slot_node = ClipSlotNode(
                    track_index=track_data["index"],
                    scene_index=scene_idx,
                    id=f"track_{track_data['index']}_slot_{scene_idx}"
                )

                # Set clip slot properties
                clip_slot_node.attributes['has_clip'] = slot_data.get("has_clip", False)
                clip_slot_node.attributes['has_stop_button'] = slot_data.get("has_stop_button", True)
                clip_slot_node.attributes['color'] = slot_data.get("color")

                # If slot has a clip, add it as a child
                if slot_data.get("has_clip") and slot_data.get("clip"):
                    clip_data = slot_data["clip"]
                    clip_node = ClipNode(
                        name=clip_data.get("name", ""),
                        clip_type=clip_data.get("type", "midi"),
                        id=f"track_{track_data['index']}_clip_{scene_idx}"
                    )
                    clip_node.attributes['start_time'] = clip_data.get("start_time", 0.0)
                    clip_node.attributes['end_time'] = clip_data.get("end_time", 0.0)
                    clip_node.attributes['length'] = clip_data.get("length", 0.0)
                    clip_node.attributes['loop_start'] = clip_data.get("loop_start", 0.0)
                    clip_node.attributes['loop_end'] = clip_data.get("loop_end", 0.0)
                    clip_node.attributes['is_playing'] = clip_data.get("is_playing", False)
                    clip_node.attributes['color'] = clip_data.get("color")

                    clip_slot_node.add_child(clip_node)

                track_node.add_child(clip_slot_node)

            # Add mixer settings
            mixer_data = track_data.get("mixer", {})
            if mixer_data:
                mixer_node = MixerNode(
                    id=f"track_{track_data['index']}_mixer"
                )
                mixer_node.attributes['volume'] = mixer_data.get("volume", 0.85)
                mixer_node.attributes['panning'] = mixer_data.get("panning", 0.0)
                mixer_node.attributes['is_muted'] = mixer_data.get("is_muted", False)
                mixer_node.attributes['is_soloed'] = mixer_data.get("is_soloed", False)

                track_node.add_child(mixer_node)

            project.add_child(track_node)

        # Add scenes
        for scene_idx, scene_data in enumerate(raw_ast.get("scenes", [])):
            scene_node = SceneNode(
                name=scene_data.get("name", ""),
                index=scene_idx,
                id=f"scene_{scene_idx}"
            )
            scene_node.attributes['color'] = scene_data.get("color")
            scene_node.attributes['tempo'] = scene_data.get("tempo")

            project.add_child(scene_node)

        # Add file references
        for file_ref in raw_ast.get("file_refs", []):
            file_ref_node = FileRefNode(
                name=file_ref.get("name"),
                path=file_ref.get("path", ""),
                hash_val=file_ref.get("hash"),
                ref_type=file_ref.get("type", "sample"),
                id=f"fileref_{uuid.uuid4().hex[:8]}"
            )

            project.add_child(file_ref_node)

        return project
