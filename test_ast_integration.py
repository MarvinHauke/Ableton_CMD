"""
Comprehensive AST Integration Test

Tests both file-based AST loading and remote script AST querying.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, 'src')

from ableton_cmd.ableton.client import AbletonClient


async def test_file_based_ast():
    """Test loading AST from .als file"""
    print("=" * 70)
    print("TEST 1: File-Based AST Loading")
    print("=" * 70)

    client = AbletonClient()

    # Find an example .als file
    als_file = "/Users/pforsten/Development/python/Ableton-AST/Example_Project/example.als"

    if not Path(als_file).exists():
        print(f"✗ Example file not found: {als_file}")
        print("  Please update the path to a valid .als file")
        return

    print(f"\nLoading: {als_file}")
    print("-" * 70)

    try:
        # Load AST from file
        ast = await client.load_ast_from_file(als_file)
        print(f"✓ AST loaded successfully!")
        print(f"  Project ID: {ast.id}")
        print(f"  Total children: {len(ast.children)}")

        # Query tracks
        print("\n📊 Querying Tracks...")
        tracks = await client.query_tracks()
        print(f"  Found {len(tracks)} tracks:")
        for i, track in enumerate(tracks[:10], 1):
            track_type = track.attributes.get('type', 'regular')
            print(f"    {i}. {track.attributes.get('name', 'Unnamed')} ({track_type})")
        if len(tracks) > 10:
            print(f"    ... and {len(tracks) - 10} more")

        # Query clips
        print("\n🎵 Querying Clips...")
        clips = await client.query_clips()
        print(f"  Found {len(clips)} clips:")
        for i, clip in enumerate(clips[:10], 1):
            clip_name = clip.attributes.get('name', 'Unnamed')
            clip_type = clip.attributes.get('clip_type', 'unknown')
            print(f"    {i}. {clip_name if clip_name else '[Empty]'} ({clip_type})")
        if len(clips) > 10:
            print(f"    ... and {len(clips) - 10} more")

        # Query devices
        print("\n🎛️  Querying Devices...")
        devices = await client.query_devices()
        print(f"  Found {len(devices)} devices:")
        for i, device in enumerate(devices[:10], 1):
            device_name = device.attributes.get('name', 'Unknown')
            device_type = device.attributes.get('device_type', 'unknown')
            print(f"    {i}. {device_name} ({device_type})")
        if len(devices) > 10:
            print(f"    ... and {len(devices) - 10} more")

        # Test search by name
        print("\n🔍 Testing Search by Name...")
        search_name = tracks[0].attributes.get('name') if tracks else None
        if search_name:
            results = await client.find_track_by_name(search_name)
            print(f"  Searching for track named '{search_name}'")
            print(f"  Found {len(results)} match(es)")

        print("\n✓ File-based AST test completed successfully!\n")
        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_remote_script_ast():
    """Test querying AST from running Ableton via remote script"""
    print("=" * 70)
    print("TEST 2: Remote Script AST Querying")
    print("=" * 70)
    print("\nThis requires:")
    print("  1. Ableton Live is running")
    print("  2. Remote script is installed and active")
    print("  3. Server is connected to Ableton")
    print()

    client = AbletonClient(host="localhost", port=9002)

    try:
        # Connect to Ableton
        print("Connecting to Ableton Live...")
        await client.connect()
        print("✓ Connected!")

        # Test ping
        print("\n🏓 Testing connection...")
        result = await client.ping()
        print(f"  {result['message']}")

        # Get tracks from Live
        print("\n📊 Querying Live Tracks (via remote script)...")
        result = await client.send_request("ast.get_tracks")
        tracks = result.get('tracks', [])
        print(f"  Found {len(tracks)} tracks:")
        for track in tracks[:10]:
            muted = " [MUTED]" if track['is_muted'] else ""
            soloed = " [SOLO]" if track['is_soloed'] else ""
            print(f"    {track['index']}. {track['name']}{muted}{soloed}")
        if len(tracks) > 10:
            print(f"    ... and {len(tracks) - 10} more")

        # Get detailed info for first track
        if tracks:
            print(f"\n🎚️  Detailed info for track 0...")
            result = await client.send_request("ast.get_track", {"track_index": 0})
            print(f"  Name: {result['name']}")
            print(f"  Muted: {result['is_muted']}")
            print(f"  Soloed: {result['is_soloed']}")
            print(f"  Devices: {len(result['devices'])}")
            if result['devices']:
                for i, device in enumerate(result['devices'][:5], 1):
                    print(f"    {i}. {device}")
            print(f"  Clip slots: {result['clip_slots']}")

        # Get clips from Live
        print("\n🎵 Querying Live Clips (via remote script)...")
        result = await client.send_request("ast.get_clips")
        clips = result.get('clips', [])
        print(f"  Found {len(clips)} clips:")
        for clip in clips[:10]:
            playing = " [PLAYING]" if clip['is_playing'] else ""
            print(f"    Track {clip['track_index']}, Scene {clip['scene_index']}: {clip['name']}{playing}")
        if len(clips) > 10:
            print(f"    ... and {len(clips) - 10} more")

        print("\n✓ Remote script AST test completed successfully!\n")

        await client.disconnect()
        return True

    except ConnectionRefusedError:
        print("✗ Connection refused - is Ableton running with the remote script?")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        if client.connected:
            await client.disconnect()
        return False


async def main():
    """Run all tests"""
    print("\n")
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 15 + "AST Integration Test Suite" + " " * 27 + "║")
    print("╚" + "═" * 68 + "╝")
    print()

    # Test 1: File-based AST
    test1_passed = await test_file_based_ast()

    # Test 2: Remote script AST
    test2_passed = await test_remote_script_ast()

    # Summary
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"  File-based AST:     {'✓ PASSED' if test1_passed else '✗ FAILED'}")
    print(f"  Remote script AST:  {'✓ PASSED' if test2_passed else '✗ FAILED'}")
    print()

    if test1_passed and test2_passed:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
