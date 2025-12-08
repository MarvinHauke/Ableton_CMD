"""
Plugin Server - TCP server for plugin connections

Listens on port 9878 for incoming plugin connections and manages them.
"""

import asyncio
from typing import Callable, Any, List
import structlog

from .connection import PluginConnection


logger = structlog.get_logger()


class PluginServer:
    """
    TCP server for plugin connections

    Accepts connections on port 9878 and creates a PluginConnection for each client.
    """

    def __init__(self, host: str = "localhost", port: int = 9878, request_handler: Callable[[str, dict], Any] = None):
        """
        Initialize the plugin server

        Args:
            host: Host to bind to (default: localhost)
            port: Port to listen on (default: 9878)
            request_handler: Async function to handle JSON-RPC requests
        """
        self.host = host
        self.port = port
        self.request_handler = request_handler
        self.server: Optional[asyncio.Server] = None
        self.connections: List[PluginConnection] = []

    async def start(self):
        """Start the plugin server"""
        if self.server:
            logger.warning("Plugin server already running")
            return

        self.server = await asyncio.start_server(
            self._handle_client, self.host, self.port
        )

        logger.info("Plugin server started", host=self.host, port=self.port)

    async def stop(self):
        """Stop the plugin server and close all connections"""
        if not self.server:
            return

        logger.info("Stopping plugin server...")

        # Close server
        self.server.close()
        await self.server.wait_closed()

        # Close all connections
        for connection in self.connections:
            await connection.close()
        self.connections.clear()

        logger.info("Plugin server stopped")

    async def _handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """
        Handle a new client connection

        Args:
            reader: Stream reader
            writer: Stream writer
        """
        client_address = writer.get_extra_info("peername")

        # Create connection handler
        connection = PluginConnection(
            reader=reader,
            writer=writer,
            client_address=client_address,
            request_handler=self.request_handler,
        )

        # Add to connections list
        self.connections.append(connection)

        try:
            # Handle connection
            await connection.handle()
        finally:
            # Remove from connections list
            if connection in self.connections:
                self.connections.remove(connection)

    async def broadcast_event(self, method: str, params: dict):
        """
        Broadcast an event to all connected plugins

        Args:
            method: Event method name
            params: Event parameters
        """
        for connection in self.connections:
            try:
                await connection.send_event(method, params)
            except Exception as e:
                logger.error(
                    "Failed to send event to plugin",
                    plugin_id=connection.plugin_id,
                    error=str(e),
                )
