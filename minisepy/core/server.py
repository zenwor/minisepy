from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Button, Input, Static
from textual.containers import Horizontal, Vertical, Container
from textual.reactive import reactive
from textual import events

import tempfile
from pathlib import Path
import sys

from minisepy.cli import MiniCLI

class MiniServer:
    def __init__(self, engine):
        self.engine = engine
        self._app = None

    def serve(self):
        self._app = MiniCLI(self.engine)
        self._app.run()