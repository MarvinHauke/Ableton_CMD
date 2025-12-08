"""
Diagnostic tool for ableton-cmd

Checks the installation and connection status.
"""

import os
import socket
import sys
from pathlib import Path


def check_remote_script_installed():
    """Check if the remote script is installed in Ableton's directory"""
    print("1. Checking remote script installation...")

    # macOS path
    macos_path = Path.home() / "Music" / "Ableton" / "User Library" / "Remote Scripts" / "ableton_cmd_remote"

    if macos_path.exists():
        print(f"   ✓ Remote script found at: {macos_path}")

        # Check for required files
        required_files = ["__init__.py", "tcp_server.py", "command_handler.py"]
        for file in required_files:
            file_path = macos_path / file
            if file_path.exists():
                print(f"   ✓ {file} exists")
            else:
                print(f"   ✗ {file} MISSING!")
                return False
        return True
    else:
        print(f"   ✗ Remote script NOT found at: {macos_path}")
        print("\n   To install:")
        print(f"   cp -r src/ableton_remote_script '{macos_path}'")
        return False


def check_port_listening(port):
    """Check if a port is listening"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        return result == 0
    except:
        return False


def test_ableton_connection():
    """Test raw connection to Ableton remote script"""
    print("\n2. Testing connection to Ableton (port 9002)...")

    if not check_port_listening(9002):
        print("   ✗ Port 9002 is NOT listening")
        print("\n   Possible issues:")
        print("   - Ableton Live is not running")
        print("   - Remote script is not loaded in Ableton")
        print("   - Remote script failed to start")
        print("\n   Next steps:")
        print("   1. Open Ableton Live")
        print("   2. Go to Preferences → Link/Tempo/MIDI → Control Surface")
        print("   3. Select 'ableton_cmd_remote' from the dropdown")
        print("   4. Check Ableton's Log.txt for errors:")
        print("      ~/Library/Preferences/Ableton/Live <version>/Log.txt")
        return False

    print("   ✓ Port 9002 is listening")

    # Try to send a test message
    print("\n3. Testing message exchange...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(('localhost', 9002))

        # Send a ping request
        request = '{"jsonrpc": "2.0", "method": "system.ping", "id": 1}\n'
        sock.sendall(request.encode('utf-8'))
        print(f"   → Sent: {request.strip()}")

        # Try to receive response
        response = sock.recv(4096)
        if response:
            print(f"   ✓ Received: {response.decode('utf-8').strip()}")
            sock.close()
            return True
        else:
            print("   ✗ No response received")
            sock.close()
            return False

    except socket.timeout:
        print("   ✗ Timeout - remote script is listening but not responding")
        print("\n   This suggests the remote script has an issue.")
        print("   Check Ableton's Log.txt for errors:")
        print("   ~/Library/Preferences/Ableton/Live <version>/Log.txt")
        return False
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False


def check_log_file():
    """Try to find and display recent Ableton log entries"""
    print("\n4. Checking Ableton Log.txt...")

    # Common Ableton log locations on macOS
    prefs_dir = Path.home() / "Library" / "Preferences" / "Ableton"

    if not prefs_dir.exists():
        print("   ✗ Ableton preferences directory not found")
        return

    # Find Log.txt in any Live version folder
    log_files = list(prefs_dir.glob("*/Log.txt"))

    if not log_files:
        print("   ✗ No Log.txt found")
        return

    # Use the most recently modified log file
    log_file = max(log_files, key=lambda p: p.stat().st_mtime)
    print(f"   ✓ Found log: {log_file}")

    # Read last 20 lines
    print("\n   Last 20 lines mentioning 'ableton-cmd':")
    try:
        with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            relevant_lines = [line for line in lines if 'ableton-cmd' in line.lower() or 'ableton_cmd' in line.lower()]

            if relevant_lines:
                for line in relevant_lines[-20:]:
                    print(f"   {line.rstrip()}")
            else:
                print("   (No entries found - remote script may not be loaded)")
    except Exception as e:
        print(f"   ✗ Error reading log: {e}")


def main():
    """Run all diagnostics"""
    print("=" * 70)
    print("ableton-cmd Diagnostic Tool")
    print("=" * 70 + "\n")

    # Check installation
    installed = check_remote_script_installed()

    if not installed:
        print("\n⚠ Please install the remote script first and restart Ableton")
        sys.exit(1)

    # Test connection
    connected = test_ableton_connection()

    # Check logs
    check_log_file()

    print("\n" + "=" * 70)
    if connected:
        print("✓ All checks passed! The system should work.")
        print("\nYou can now run: python main.py")
    else:
        print("✗ Connection test failed")
        print("\nTroubleshooting steps:")
        print("1. Make sure Ableton Live is running")
        print("2. Activate the remote script in Ableton:")
        print("   Preferences → Link/Tempo/MIDI → Control Surface → ableton_cmd_remote")
        print("3. Check Ableton's Log.txt for error messages")
        print("4. Restart Ableton Live if you just installed the script")
    print("=" * 70)


if __name__ == "__main__":
    main()
