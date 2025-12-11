"""
Main Server Orchestrator

Connects all components together:
- Plugin Server (listens for plugins on port 9878)
- Ableton Client (connects to Ableton on port 9877)
- Request routing (forwards plugin requests to Ableton)
"""

import asyncio
from typing import Any, Dict
import structlog

from .ableton.client import AbletonClient
from .plugin.server import PluginServer
from .ast.client import ASTClient


logger = structlog.get_logger()


class AbletonCmdServer:
    """
    Main server orchestrator

    Connects the plugin server and Ableton client, routing requests between them.
    """

    def __init__(
        self,
        ableton_host: str = "localhost",
        ableton_port: int = 9002,
        plugin_host: str = "localhost",
        plugin_port: int = 9878,
    ):
        """
        Initialize the server

        Args:
            ableton_host: Ableton remote script host
            ableton_port: Ableton remote script port
            plugin_host: Plugin server host
            plugin_port: Plugin server port
        """
        self.ableton_host = ableton_host
        self.ableton_port = ableton_port
        self.plugin_host = plugin_host
        self.plugin_port = plugin_port

        # Initialize components
        self.ast_client = ASTClient()
        self.ableton_client = AbletonClient(
            host=ableton_host, port=ableton_port, ast_client=self.ast_client
        )
        self.plugin_server = PluginServer(
            host=plugin_host, port=plugin_port, request_handler=self._handle_plugin_request
        )

        self.running = False

    async def start(self):
        """Start the server"""
        if self.running:
            logger.warning("Server already running")
            return

        self.running = True

        logger.info("Starting ableton-cmd server...")

        try:
            # Connect to Ableton
            logger.info("Connecting to Ableton Live...")
            await self.ableton_client.connect()

            # Verify connection with ping
            result = await self.ableton_client.ping()
            logger.info("Ableton connection verified", result=result)

            # Start plugin server
            logger.info("Starting plugin server...")
            await self.plugin_server.start()

            logger.info(
                "ableton-cmd server started",
                ableton=f"{self.ableton_host}:{self.ableton_port}",
                plugins=f"{self.plugin_host}:{self.plugin_port}",
            )

        except Exception as e:
            logger.error("Failed to start server", error=str(e))
            await self.stop()
            raise

    async def stop(self):
        """Stop the server"""
        if not self.running:
            return

        logger.info("Stopping ableton-cmd server...")

        self.running = False

        # Stop plugin server
        await self.plugin_server.stop()

        # Disconnect from Ableton
        await self.ableton_client.disconnect()

        logger.info("ableton-cmd server stopped")

    async def _handle_plugin_request(self, method: str, params: Dict[str, Any]) -> Any:
        """
        Handle a request from a plugin

        Routes the request to Ableton and returns the result.

        Args:
            method: JSON-RPC method name
            params: Method parameters

        Returns:
            Result from Ableton

        Raises:
            Exception: If request fails
        """
        logger.debug("Handling plugin request", method=method, params=params)

        try:
            # Forward request to Ableton
            result = await self.ableton_client.send_request(method, params)

            logger.debug("Request successful", method=method, result=result)
            return result

        except Exception as e:
            logger.error("Request failed", method=method, error=str(e))
            raise

    async def run(self):
        """Run the server (blocking)"""
        # Only start if not already started
        if not self.running:
            await self.start()

        try:
            # Keep running until interrupted
            while self.running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        finally:
            await self.stop()
