"""
Simple Python Test Client for ableton-cmd

This demonstrates how to connect to the ableton-cmd server and send commands.
It serves as both a test client and an example for plugin developers.

Usage:
    python examples/python/simple_client.py
"""

import asyncio
import json
import sys


class AbletonClient:
    """Simple JSON-RPC client for ableton-cmd"""

    def __init__(self, host: str = "localhost", port: int = 9878):
        """
        Initialize the client

        Args:
            host: Server host (default: localhost)
            port: Server port (default: 9878)
        """
        self.host = host
        self.port = port
        self.reader = None
        self.writer = None
        self.request_id = 0

    async def connect(self):
        """Connect to the ableton-cmd server"""
        print(f"Connecting to {self.host}:{self.port}...")
        self.reader, self.writer = await asyncio.open_connection(self.host, self.port)
        print("Connected!")

    async def disconnect(self):
        """Disconnect from the server"""
        if self.writer:
            self.writer.close()
            await self.writer.wait_closed()
        print("Disconnected")

    async def call(self, method: str, params: dict = None):
        """
        Call a JSON-RPC method

        Args:
            method: Method name (e.g., "transport.play")
            params: Optional parameters dict

        Returns:
            Result from the server
        """
        self.request_id += 1

        # Create JSON-RPC request
        request = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params or {},
            "id": self.request_id,
        }

        # Send request
        message = json.dumps(request) + "\n"
        self.writer.write(message.encode("utf-8"))
        await self.writer.drain()

        print(f"→ {method}({params or {}})")

        # Receive response
        response_line = await self.reader.readline()
        response = json.loads(response_line.decode("utf-8"))

        # Check for error
        if "error" in response:
            error = response["error"]
            print(f"✗ Error: {error['message']} (code: {error['code']})")
            return None

        # Return result
        result = response.get("result")
        print(f"✓ {result}")
        return result


async def main():
    """Main test routine"""
    client = AbletonClient()

    try:
        # Connect to server
        await client.connect()

        print("\n" + "=" * 60)
        print("Testing ableton-cmd server")
        print("=" * 60 + "\n")

        # Test system commands
        print("1. Testing system commands:")
        await client.call("system.ping")
        await client.call("system.get_version")
        capabilities = await client.call("system.get_capabilities")
        if capabilities:
            print(f"   Available methods: {len(capabilities['methods'])}")

        # Test transport commands
        print("\n2. Testing transport commands:")
        tempo = await client.call("transport.get_tempo")
        state = await client.call("transport.get_state")

        print("\n3. Testing transport control:")
        await client.call("transport.play")
        await asyncio.sleep(2)  # Play for 2 seconds

        await client.call("transport.stop")
        await asyncio.sleep(1)

        print("\n4. Testing tempo change:")
        await client.call("transport.set_tempo", {"tempo": 140.0})
        new_tempo = await client.call("transport.get_tempo")

        print("\n" + "=" * 60)
        print("All tests completed successfully!")
        print("=" * 60)

    except ConnectionRefusedError:
        print("\n✗ Connection refused!")
        print("  Make sure:")
        print("  1. Ableton Live is running")
        print("  2. ableton_cmd_remote script is installed and activated in Ableton")
        print("  3. ableton-cmd server is running (python main.py)")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)
    finally:
        await client.disconnect()


if __name__ == "__main__":
    print("ableton-cmd Test Client v0.1.0\n")
    asyncio.run(main())
