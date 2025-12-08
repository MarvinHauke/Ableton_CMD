"""
TCP Server for the Ableton Remote Script

Runs a TCP server on port 9877 inside Ableton Live's Python environment
to receive commands from the external ableton-cmd server.
"""

import socket
import threading
import json
from typing import Callable, Optional


class TCPServer:
    """
    Simple TCP server that runs in a background thread

    Accepts connections on port 9877 and handles JSON-RPC messages
    by delegating to the command handler.
    """

    def __init__(self, port: int, command_handler, log_func: Optional[Callable] = None):
        """
        Initialize the TCP server

        Args:
            port: Port to listen on (default: 9002)
            command_handler: Command handler instance
            log_func: Optional logging function
        """
        self.port = port
        self.command_handler = command_handler
        self.log = log_func if log_func else lambda msg: None
        self.server_socket = None
        self.running = False
        self.server_thread = None
        self.client_threads = []

    def start(self):
        """Start the TCP server in a background thread"""
        if self.running:
            self.log("TCP server already running")
            return

        self.running = True
        self.server_thread = threading.Thread(target=self._run_server, daemon=True)
        self.server_thread.start()
        self.log(f"TCP server started on port {self.port}")

    def stop(self):
        """Stop the TCP server and close all connections"""
        if not self.running:
            return

        self.running = False

        # Close server socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except Exception as e:
                self.log(f"Error closing server socket: {e}")

        # Wait for server thread to finish
        if self.server_thread:
            self.server_thread.join(timeout=2.0)

        self.log("TCP server stopped")

    def _run_server(self):
        """Main server loop (runs in background thread)"""
        try:
            # Create server socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            # Disable Nagle's algorithm for lower latency
            self.server_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.server_socket.bind(("localhost", self.port))
            self.server_socket.listen(5)
            self.server_socket.settimeout(0.1)  # Reduce timeout for faster shutdown

            self.log(f"Listening on localhost:{self.port}")

            while self.running:
                try:
                    # Accept new connection
                    client_socket, address = self.server_socket.accept()
                    # Disable Nagle's algorithm on client socket for lower latency
                    client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    self.log(f"Connection from {address}")

                    # Handle client in a separate thread
                    client_thread = threading.Thread(
                        target=self._handle_client, args=(client_socket,), daemon=True
                    )
                    client_thread.start()
                    self.client_threads.append(client_thread)

                except socket.timeout:
                    # Timeout allows us to check self.running periodically
                    continue
                except Exception as e:
                    if self.running:
                        self.log(f"Error accepting connection: {e}")

        except Exception as e:
            self.log(f"Server error: {e}")
        finally:
            if self.server_socket:
                self.server_socket.close()

    def _handle_client(self, client_socket: socket.socket):
        """
        Handle a client connection

        Args:
            client_socket: The client socket
        """
        buffer = ""

        try:
            while self.running:
                # Receive data
                data = client_socket.recv(4096)
                if not data:
                    break

                buffer += data.decode("utf-8")

                # Process complete messages (newline-delimited)
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if line.strip():
                        response = self._process_message(line.strip())
                        if response:
                            # Send response back to client
                            client_socket.sendall((response + "\n").encode("utf-8"))

        except Exception as e:
            self.log(f"Client handler error: {e}")
        finally:
            try:
                client_socket.close()
            except:
                pass

    def _process_message(self, message: str) -> Optional[str]:
        """
        Process a JSON-RPC message

        Args:
            message: JSON string containing the request

        Returns:
            JSON string containing the response (or None for notifications)
        """
        try:
            request = json.loads(message)

            # Validate JSON-RPC 2.0 format
            if request.get("jsonrpc") != "2.0":
                return self._error_response(
                    None, -32600, "Invalid Request: jsonrpc must be '2.0'"
                )

            method = request.get("method")
            params = request.get("params", {})
            request_id = request.get("id")

            if not method:
                return self._error_response(request_id, -32600, "Invalid Request: missing method")

            # Execute command via command handler
            try:
                result = self.command_handler.execute(method, params)

                # If id is None, it's a notification - no response needed
                if request_id is None:
                    return None

                return json.dumps({"jsonrpc": "2.0", "result": result, "id": request_id})

            except Exception as e:
                if request_id is None:
                    return None

                return self._error_response(
                    request_id,
                    -32603,
                    f"Internal error: {str(e)}",
                )

        except json.JSONDecodeError as e:
            return self._error_response(None, -32700, f"Parse error: {str(e)}")
        except Exception as e:
            return self._error_response(None, -32603, f"Internal error: {str(e)}")

    def _error_response(self, request_id, code: int, message: str) -> str:
        """
        Create a JSON-RPC error response

        Args:
            request_id: Request ID (or None)
            code: Error code
            message: Error message

        Returns:
            JSON string containing the error response
        """
        return json.dumps(
            {
                "jsonrpc": "2.0",
                "error": {"code": code, "message": message},
                "id": request_id,
            }
        )
