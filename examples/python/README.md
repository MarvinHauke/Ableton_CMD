# Python Test Client

Simple Python client for testing the ableton-cmd server.

## Prerequisites

1. Ableton Live must be running
2. The `ableton_cmd_remote` script must be installed in Ableton's Remote Scripts folder
3. The ableton-cmd server must be running (`python main.py`)

## Installation

The test client has no dependencies beyond Python 3.11+. It uses only standard library modules.

## Usage

```bash
python examples/python/simple_client.py
```

## What it tests

The client tests:
- Connection to the ableton-cmd server
- System commands (ping, get_version, get_capabilities)
- Transport state queries (get_tempo, get_state)
- Transport control (play, stop)
- Parameter changes (set_tempo)

## Output

You should see output like:

```
ableton-cmd Test Client v0.1.0

Connecting to localhost:9878...
Connected!

============================================================
Testing ableton-cmd server
============================================================

1. Testing system commands:
→ system.ping({})
✓ {'status': 'ok', 'message': 'pong'}
→ system.get_version({})
✓ {'version': '0.1.0', 'api_version': '1.0'}
...
```

## Building Your Own Plugin

This example demonstrates the basic pattern for building plugins:

1. Open a TCP connection to `localhost:9878`
2. Send JSON-RPC 2.0 requests (newline-delimited JSON)
3. Receive JSON-RPC 2.0 responses
4. Close the connection when done

The JSON-RPC 2.0 format is:

**Request:**
```json
{
  "jsonrpc": "2.0",
  "method": "transport.play",
  "params": {},
  "id": 1
}
```

**Response:**
```json
{
  "jsonrpc": "2.0",
  "result": {"status": "playing"},
  "id": 1
}
```

See the [protocol documentation](../../docs/protocol.md) for the complete specification (coming in Phase 6).
