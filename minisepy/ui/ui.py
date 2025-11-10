from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Button, Input, Static
from textual.containers import Horizontal
from rich.markdown import Markdown

class SearchApp(App):
    CSS_PATH = "style.css"

    def __init__(self, engine):
        super().__init__()
        self.engine = engine
        self.mode = None

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Static("🧠  Advanced Search Engine", classes="title")

        # Dynamically render only available features
        with Horizontal(classes="button-bar"):
            for name in self.engine.enabled_indexes:
                yield Button(name.capitalize(), id=name)
            for name in self.engine.enabled_rankers:
                yield Button(name.capitalize(), id=name)

        yield Static("Enter query below:", classes="label")
        yield Input(placeholder="Type your query here...", id="query_input")
        yield Static("", id="results")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.mode = event.button.id
        self.query_one("#results", Static).update(
            f"[bold green]Mode set to:[/bold green] {self.mode}"
        )

    def on_input_submitted(self, message: Input.Submitted) -> None:
        query = message.value.strip()
        if not query:
            return

        result_widget = self.query_one("#results", Static)
        mode = self.mode or "default"
        fn = getattr(self.engine, f"search_{mode}", None) or getattr(self.engine, f"rank_{mode}", None)

        if fn:
            results = fn(query)
        else:
            results = ["Please select a valid mode."]

        result_widget.update(Markdown("\n".join(results)))
