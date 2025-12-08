"""
Plugin Connection Handler

Manages individual plugin connections and handles JSON-RPC message processing.
"""

import asyncio
from typing import Optional, Callable, Any
import structlog

from .jsonrpc import JSONRPCParser, JSONRPCRequest, JSONRPCResponse, JSONRPCError


logger = structlog.get_logger()


class PluginConnection:
    """
    Handles a single plugin connection

    Manages the lifecycle of a plugin connection, receiving JSON-RPC requests
    and sending responses.
    """

    def __init__(
        self,
        reader: asyncio.StreamReader,
        writer: asyncio.StreamWriter,
        client_address: tuple,
        request_handler: Callable[[str, dict], Any],
    ):
        """
        Initialize plugin connection

        Args:
            reader: Stream reader
            writer: Stream writer
            client_address: Client address tuple (host, port)
            request_handler: Async function to handle requests
        """
        self.reader = reader
        self.writer = writer
        self.client_address = client_address
        self.request_handler = request_handler
        self.connected = True
        self.plugin_id = f"{client_address[0]}:{client_address[1]}"

        logger.info("Plugin connected", plugin_id=self.plugin_id)

    async def handle(self):
        """Main loop for handling plugin communication"""
        buffer = ""

        try:
            while self.connected:
                # Read data from plugin
                data = await self.reader.read(4096)
                if not data:
                    logger.info("Plugin disconnected", plugin_id=self.plugin_id)
                    break

                buffer += data.decode("utf-8")

                # Process complete messages (newline-delimited)
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if line.strip():
                        await self._process_message(line.strip())

        except asyncio.CancelledError:
            logger.debug("Plugin connection cancelled", plugin_id=self.plugin_id)
            raise
        except Exception as e:
            logger.error("Error handling plugin connection", plugin_id=self.plugin_id, error=str(e))
        finally:
            await self.close()

    async def _process_message(self, message: str):
        """
        Process a JSON-RPC message from the plugin

        Args:
            message: JSON string containing the request
        """
        try:
            logger.debug("Received from plugin", plugin_id=self.plugin_id, message=message)

            # Parse request
            try:
                request = JSONRPCParser.parse_request(message)
            except ValueError as e:
                # Send parse error response
                error = JSONRPCError.parse_error(str(e))
                response = JSONRPCResponse.error_response(error, request_id=None)
                await self._send_message(response.to_json())
                return

            # Handle notification (no response needed)
            if request.is_notification():
                # For now, just log notifications
                # In Phase 2, this will handle event subscriptions
                logger.info(
                    "Received notification", plugin_id=self.plugin_id, method=request.method
                )
                return

            # Execute request
            try:
                result = await self.request_handler(request.method, request.params or {})
                response = JSONRPCResponse.success(result, request.id)
            except ValueError as e:
                # Method not found or invalid params
                error = JSONRPCError.method_not_found(request.method)
                response = JSONRPCResponse.error_response(error, request.id)
            except Exception as e:
                # Internal error
                error = JSONRPCError.internal_error(str(e))
                response = JSONRPCResponse.error_response(error, request.id)

            # Send response
            await self._send_message(response.to_json())

        except Exception as e:
            logger.error("Failed to process message", plugin_id=self.plugin_id, error=str(e))

    async def _send_message(self, message: str):
        """
        Send a message to the plugin

        Args:
            message: JSON string to send
        """
        if not self.connected:
            return

        try:
            self.writer.write((message + "\n").encode("utf-8"))
            await self.writer.drain()
            logger.debug("Sent to plugin", plugin_id=self.plugin_id, message=message)
        except Exception as e:
            logger.error("Failed to send message to plugin", plugin_id=self.plugin_id, error=str(e))
            await self.close()

    async def send_event(self, method: str, params: dict):
        """
        Send an event notification to the plugin

        Args:
            method: Event method name (e.g., "event.tempo_changed")
            params: Event parameters
        """
        notification = JSONRPCParser.create_notification(method, params)
        await self._send_message(notification.to_json())

    async def close(self):
        """Close the connection"""
        if not self.connected:
            return

        self.connected = False

        try:
            self.writer.close()
            await self.writer.wait_closed()
        except Exception as e:
            logger.error("Error closing plugin connection", plugin_id=self.plugin_id, error=str(e))

        logger.info("Plugin connection closed", plugin_id=self.plugin_id)
