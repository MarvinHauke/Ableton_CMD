"""Test script for AST loading"""
import asyncio
import sys

sys.path.insert(0, 'src')

from ableton_cmd.ast import ASTClient


async def main():
    """Test AST loading"""
    client = ASTClient()

    # Test file path
    als_file = "/Users/pforsten/Development/python/Ableton-AST/Example_Project/example.als"

    print(f"Loading AST from: {als_file}")
    ast = await client.load_from_file(als_file)

    print(f"\n✓ AST loaded successfully!")
    print(f"  Project name: {ast.attributes.get('name', 'Unknown')}")
    print(f"  Node ID: {ast.id}")
    print(f"  Node type: {ast.node_type}")
    print(f"  Children: {len(ast.children)}")

    # Query tracks
    print("\n--- Querying Tracks ---")
    tracks = client.get_all_tracks()
    print(f"Found {len(tracks)} tracks:")
    for i, track in enumerate(tracks[:5], 1):  # Show first 5
        print(f"  {i}. {track.attributes.get('name', 'Unnamed')} (ID: {track.id})")

    # Query clips
    print("\n--- Querying Clips ---")
    clips = client.get_all_clips()
    print(f"Found {len(clips)} clips:")
    for i, clip in enumerate(clips[:5], 1):  # Show first 5
        print(f"  {i}. {clip.attributes.get('name', 'Unnamed')} (ID: {clip.id})")

    # Query devices
    print("\n--- Querying Devices ---")
    devices = client.get_all_devices()
    print(f"Found {len(devices)} devices:")
    for i, device in enumerate(devices[:5], 1):  # Show first 5
        print(f"  {i}. {device.attributes.get('name', 'Unnamed')} (ID: {device.id})")

    print("\n✓ All tests passed!")


if __name__ == "__main__":
    asyncio.run(main())
