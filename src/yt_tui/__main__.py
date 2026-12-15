"""Allow running the application with ``python -m yt_tui``."""

import sys

from .cli import main

sys.exit(main())
