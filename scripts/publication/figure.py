"""Expose the bundled PaperFig CLI without a second installation."""
from paperfig.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
