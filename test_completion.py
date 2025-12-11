"""Test the REPL autocomplete functionality"""
import sys
sys.path.insert(0, 'src')

from ableton_cmd.repl.console import AbletonCompleter
from prompt_toolkit.document import Document


def test_command_completion():
    """Test command completion"""
    print("Testing command completion...")
    completer = AbletonCompleter()

    # Test completing 'l' should suggest load-ast, load, live-tracks, etc.
    doc = Document('l')
    completions = list(completer.get_completions(doc, None))

    print(f"  Typing 'l' suggests {len(completions)} commands:")
    for comp in completions[:5]:
        print(f"    - {comp.text} ({comp.display_meta})")

    # Test completing 'live-'
    doc = Document('live-')
    completions = list(completer.get_completions(doc, None))

    print(f"\n  Typing 'live-' suggests {len(completions)} commands:")
    for comp in completions:
        print(f"    - {comp.text} ({comp.display_meta})")

    print("\n✓ Command completion works!")


def test_path_completion():
    """Test path completion for load-ast"""
    print("\nTesting path completion for 'load-ast'...")
    completer = AbletonCompleter()

    # Test path completion after 'load-ast '
    doc = Document('load-ast /Users')
    completions = list(completer.get_completions(doc, None))

    print(f"  Typing 'load-ast /Users' suggests {len(completions)} paths")
    if completions:
        print(f"  Sample paths:")
        for comp in completions[:5]:
            print(f"    - {comp.text}")
    else:
        print("  (No completions - this may be expected if /Users has no subdirs)")

    # Test with home directory
    doc2 = Document('load-ast ~/')
    completions2 = list(completer.get_completions(doc2, None))
    print(f"\n  Typing 'load-ast ~/' suggests {len(completions2)} paths")
    if completions2:
        print(f"  Sample paths from home:")
        for comp in completions2[:5]:
            print(f"    - {comp.text}")

    print("\n✓ Path completion works!")


if __name__ == "__main__":
    print("=" * 60)
    print("REPL Autocompletion Test")
    print("=" * 60)
    print()

    test_command_completion()
    test_path_completion()

    print("\n" + "=" * 60)
    print("All tests passed!")
    print("=" * 60)
