"""
Ableton Client - Socket connection to Ableton Live Remote Script

Connects to the remote script running inside Ableton Live (localhost:9002)
and provides async methods for sending commands and receiving responses.
"""

import asyncio
import json
import socket
from typing import Any, Dict, Optional
import structlog

from ..plugin.jsonrpc import JSONRPCRequest, JSONRPCResponse, JSONRPCParser, JSONRPCError


logger = structlog.get_logger()


class AbletonClient:
    """
    Async TCP client for communicating with Ableton Live Remote Script

    Connects to localhost:9002 and sends JSON-RPC 2.0 messages.
    """

    def __init__(self, host: str = "localhost", port: int = 9002, ast_client=None):
        """
        Initialize the Ableton client

        Args:
            host: Hostname (default: localhost)
            port: Port number (default: 9002)
            ast_client: Optional AST client for querying project structure
        """
        self.host = host
        self.port = port
        self.reader: Optional[asyncio.StreamReader] = None
        self.writer: Optional[asyncio.StreamWriter] = None
        self.connected = False
        self.request_id_counter = 0
        self.pending_requests: Dict[int, asyncio.Future] = {}
        self._receive_task: Optional[asyncio.Task] = None
        self.ast_client = ast_client

    async def connect(self):
        """Connect to Ableton Live Remote Script"""
        if self.connected:
            logger.warning("Already connected to Ableton")
            return

        try:
            self.reader, self.writer = await asyncio.open_connection(self.host, self.port)

            # Disable Nagle's algorithm for lower latency
            sock = self.writer.get_extra_info('socket')
            if sock:
                sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

            self.connected = True

            # Start background task to receive responses
            self._receive_task = asyncio.create_task(self._receive_loop())

            logger.info("Connected to Ableton Live", host=self.host, port=self.port)
        except Exception as e:
            logger.error("Failed to connect to Ableton", error=str(e))
            raise

    async def disconnect(self):
        """Disconnect from Ableton Live Remote Script"""
        if not self.connected:
            return

        self.connected = False

        # Cancel receive task
        if self._receive_task:
            self._receive_task.cancel()
            try:
                await self._receive_task
            except asyncio.CancelledError:
                pass

        # Close connection
        if self.writer:
            try:
                self.writer.close()
                await self.writer.wait_closed()
            except Exception as e:
                logger.error("Error closing connection", error=str(e))

        # Cancel all pending requests
        for future in self.pending_requests.values():
            if not future.done():
                future.set_exception(ConnectionError("Disconnected from Ableton"))
        self.pending_requests.clear()

        logger.info("Disconnected from Ableton")

    async def send_request(self, method: str, params: Optional[Dict[str, Any]] = None, timeout: float = 5.0) -> Any:
        """
        Send a JSON-RPC request and wait for response

        Args:
            method: The method name (e.g., "transport.play")
            params: Optional parameters dict
            timeout: Timeout in seconds (default: 5.0)

        Returns:
            The result from the response

        Raises:
            ConnectionError: If not connected
            TimeoutError: If request times out
            ValueError: If response contains an error
        """
        if not self.connected:
            raise ConnectionError("Not connected to Ableton")

        # Generate unique request ID
        request_id = self._next_request_id()

        # Create request
        request = JSONRPCParser.create_request(method=method, params=params, request_id=request_id)

        # Create future for response
        future: asyncio.Future = asyncio.Future()
        self.pending_requests[request_id] = future

        try:
            # Send request
            await self._send_message(request.to_json())

            # Wait for response with timeout
            response = await asyncio.wait_for(future, timeout=timeout)

            # Check for error
            if isinstance(response, JSONRPCResponse) and response.is_error():
                error = response.error
                raise ValueError(f"{error.message} (code: {error.code})")

            return response.result if isinstance(response, JSONRPCResponse) else response

        except asyncio.TimeoutError:
            # Remove pending request
            self.pending_requests.pop(request_id, None)
            raise TimeoutError(f"Request timed out after {timeout}s: {method}")
        except Exception as e:
            # Remove pending request
            self.pending_requests.pop(request_id, None)
            raise

    async def send_notification(self, method: str, params: Optional[Dict[str, Any]] = None):
        """
        Send a JSON-RPC notification (no response expected)

        Args:
            method: The method name
            params: Optional parameters dict

        Raises:
            ConnectionError: If not connected
        """
        if not self.connected:
            raise ConnectionError("Not connected to Ableton")

        notification = JSONRPCParser.create_notification(method=method, params=params)
        await self._send_message(notification.to_json())

    async def _send_message(self, message: str):
        """
        Send a message to Ableton

        Args:
            message: JSON string to send

        Raises:
            ConnectionError: If not connected or write fails
        """
        if not self.writer:
            raise ConnectionError("Not connected")

        try:
            # Send message with newline delimiter
            self.writer.write((message + "\n").encode("utf-8"))
            await self.writer.drain()
            logger.debug("Sent message to Ableton", message=message)
        except Exception as e:
            logger.error("Failed to send message", error=str(e))
            raise ConnectionError(f"Failed to send message: {e}")

    async def _receive_loop(self):
        """Background task to receive responses from Ableton"""
        buffer = ""

        try:
            while self.connected and self.reader:
                # Read data
                data = await self.reader.read(4096)
                if not data:
                    logger.warning("Connection closed by Ableton")
                    break

                buffer += data.decode("utf-8")

                # Process complete messages (newline-delimited)
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if line.strip():
                        await self._handle_response(line.strip())

        except asyncio.CancelledError:
            logger.debug("Receive loop cancelled")
            raise
        except Exception as e:
            logger.error("Error in receive loop", error=str(e))
        finally:
            if self.connected:
                await self.disconnect()

    async def _handle_response(self, message: str):
        """
        Handle a response from Ableton

        Args:
            message: JSON string containing the response
        """
        try:
            logger.debug("Received message from Ableton", message=message)

            # Parse response
            response = JSONRPCParser.parse_response(message)

            # Find pending request
            if response.id is not None:
                future = self.pending_requests.pop(response.id, None)
                if future and not future.done():
                    future.set_result(response)
                else:
                    logger.warning("Received response for unknown request", request_id=response.id)

        except Exception as e:
            logger.error("Failed to handle response", error=str(e), message=message)

    def _next_request_id(self) -> int:
        """Generate next request ID"""
        self.request_id_counter += 1
        return self.request_id_counter

    # Convenience methods for common operations

    async def ping(self) -> Dict[str, str]:
        """Ping Ableton (health check)"""
        return await self.send_request("system.ping")

    async def get_capabilities(self) -> Dict[str, Any]:
        """Get list of available methods"""
        return await self.send_request("system.get_capabilities")

    async def play(self) -> Dict[str, str]:
        """Start playback"""
        return await self.send_request("transport.play")

    async def stop(self) -> Dict[str, str]:
        """Stop playback"""
        return await self.send_request("transport.stop")

    async def toggle_play(self) -> Dict[str, str]:
        """Toggle play/stop"""
        return await self.send_request("transport.toggle_play")

    async def get_tempo(self) -> float:
        """Get current tempo"""
        result = await self.send_request("transport.get_tempo")
        return result["tempo"]

    async def set_tempo(self, tempo: float) -> float:
        """Set tempo"""
        result = await self.send_request("transport.set_tempo", {"tempo": tempo})
        return result["tempo"]

    async def get_transport_state(self) -> Dict[str, Any]:
        """Get transport state"""
        return await self.send_request("transport.get_state")

    # AST Query Methods

    async def load_ast_from_file(self, als_path: str):
        """
        Load AST from .als file

        Args:
            als_path: Path to the .als file

        Returns:
            ProjectNode root of the AST

        Raises:
            ValueError: If AST client not configured
            FileNotFoundError: If file doesn't exist
        """
        if not self.ast_client:
            raise ValueError("AST client not configured")

        from pathlib import Path
        return await self.ast_client.load_from_file(Path(als_path))

    async def query_tracks(self):
        """
        Get all tracks from AST

        Returns:
            List of track nodes

        Raises:
            ValueError: If AST client not configured or no AST loaded
        """
        if not self.ast_client:
            raise ValueError("AST client not configured")

        return self.ast_client.get_all_tracks()

    async def query_clips(self):
        """
        Get all clips from AST

        Returns:
            List of clip nodes

        Raises:
            ValueError: If AST client not configured or no AST loaded
        """
        if not self.ast_client:
            raise ValueError("AST client not configured")

        return self.ast_client.get_all_clips()

    async def query_devices(self):
        """
        Get all devices from AST

        Returns:
            List of device nodes

        Raises:
            ValueError: If AST client not configured or no AST loaded
        """
        if not self.ast_client:
            raise ValueError("AST client not configured")

        return self.ast_client.get_all_devices()

    async def query_scenes(self):
        """
        Get all scenes from AST

        Returns:
            List of scene nodes

        Raises:
            ValueError: If AST client not configured or no AST loaded
        """
        if not self.ast_client:
            raise ValueError("AST client not configured")

        return self.ast_client.get_all_scenes()

    async def find_track_by_name(self, name: str):
        """
        Find track by name

        Args:
            name: Track name to search for

        Returns:
            List of matching track nodes

        Raises:
            ValueError: If AST client not configured or no AST loaded
        """
        if not self.ast_client:
            raise ValueError("AST client not configured")

        from ableton_ast.ast import NodeType
        return self.ast_client.find_by_name(name, NodeType.TRACK)
