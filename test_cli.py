#!/usr/bin/env python3
"""Test script for MCPify CLI functionality."""

import sys
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

from mcpify.cli.simple_cli import main

if __name__ == "__main__":
    main()

