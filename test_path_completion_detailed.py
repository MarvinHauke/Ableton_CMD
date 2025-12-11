"""Detailed test of path completion"""
import sys
sys.path.insert(0, 'src')

from ableton_cmd.repl.console import AbletonCompleter
from prompt_toolkit.document import Document


def test_various_paths():
    """Test path completion with various paths"""
    completer = AbletonCompleter()

    test_cases = [
        ('load-ast /', 'Root directory'),
        ('load-ast /Users/', 'Users directory'),
        ('load-ast ~/', 'Home directory'),
        ('load-ast ~/Music/', 'Music directory'),
        ('load-ast ~/Desktop/', 'Desktop directory'),
    ]

    print("=" * 70)
    print("Path Completion Test - Detailed Results")
    print("=" * 70)

    for text, description in test_cases:
        print(f"\n{description}: '{text}'")
        doc = Document(text)
        completions = list(completer.get_completions(doc, None))

        if completions:
            print(f"  Found {len(completions)} completions:")
            for i, comp in enumerate(completions[:10], 1):
                # Get the actual completion text
                display = comp.text if comp.text else comp.display_text
                print(f"    {i}. {display}")
            if len(completions) > 10:
                print(f"    ... and {len(completions) - 10} more")
        else:
            print(f"  No completions (directory may be empty or not exist)")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    test_various_paths()
