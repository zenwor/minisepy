from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Button, Input, Static
from textual.containers import Container, Horizontal, Vertical
from textual.reactive import reactive

CSS_PATH = "./style.css"
MINISEPY_TITLE = """\
            _       _                      
  _ __ ___ (_)_ __ (_)___  ___ _ __  _   _ 
 | '_ ` _ \\| | '_ \\| / __|/ _ \\ '_ \\| | | |
 | | | | | | | | | | \\__ \\  __/ |_) | |_| |
 |_| |_| |_|_|_| |_|_|___/\\___| .__/ \\__, |
                              |_|    |___/"""
                              
class MiniCLI(App):
    CSS_PATH = CSS_PATH
    
    selected_index = reactive(None)
    selected_ranker = reactive(None)
    
    def __init__(self, engine, **kwargs):
        super().__init__(**kwargs)
        self.engine = engine
        self.query_placeholder = "Type query..."
        self._button_id_map = {}
    
    @property
    def available_indexes(self):
        return list(self.engine.indexers)
    
    @property
    def available_rankers(self):
        return list(self.engine.rankers)
    
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        # Root vertical container, centered
        with Vertical(classes="root-container"):
            with Container(id="main-panel"):
                yield Static(MINISEPY_TITLE, classes="title", markup=False)                
    
                # Horizontal container for INDEX | RANK
                with Horizontal(id="mode-panels"):
                    if self.available_indexes:
                        with Vertical(id="index-panel"):
                            yield Static("INDEX:", classes="mode-label")
                            with Horizontal(classes="button-bar"):
                                for idx, name in enumerate(self.available_indexes, start=1):
                                    safe_id = f"idx_{name.replace('-', '_')}"
                                    yield Button(label=f"[{idx}] {name.upper()}", id=safe_id)
                    if self.available_rankers:
                        with Vertical(id="rank-panel"):
                            yield Static("RANK:", classes="mode-label")
                            with Horizontal(classes="button-bar"):
                                for rdx, name in enumerate(self.available_rankers, start=1):
                                    safe_id = f"rank_{name.replace('-', '_')}"
                                    yield Button(label=f"[{rdx}] {name.upper()}", id=safe_id)
                
                # Query input and results
                yield Input(placeholder=self.query_placeholder, id="query_input")
                yield Static("", id="results")
                
                # Status bar
                yield Static(self._format_status(), id="status-bar")
        
        yield Footer()
    
    def _format_status(self) -> str:
        """Format the status bar text."""
        index_text = self.selected_index.upper() if self.selected_index else "NONE"
        ranker_text = self.selected_ranker.upper() if self.selected_ranker else "NONE"
        return f"> MODE: {index_text} INDEX | {ranker_text} RANK | Logic: AND (all terms required)"
    
    def _update_status(self) -> None:
        """Update the status bar text."""
        status_widget = self.query_one("#status-bar", Static)
        status_widget.update(self._format_status())
    
    async def on_mount(self) -> None:
        self.query_one("#query_input", Input).focus()
    
    async def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        
        if bid.startswith("idx_"):
            # Clear previous index selection
            for button in self.query("Button"):
                if button.id and button.id.startswith("idx_"):
                    button.remove_class("selected")
            
            # Set new selection
            name = bid[4:].replace('_', '-')
            self.selected_index = name
            event.button.add_class("selected")
            
        elif bid.startswith("rank_"):
            # Clear previous ranker selection
            for button in self.query("Button"):
                if button.id and button.id.startswith("rank_"):
                    button.remove_class("selected")
            
            # Set new selection
            name = bid[5:].replace('_', '-')
            self.selected_ranker = name
            event.button.add_class("selected")
        
        self._update_status()
        self.query_one("#query_input", Input).focus()
    
    async def on_input_submitted(self, message: Input.Submitted) -> None:
        query = message.value.strip()
        if not query:
            return
        
        # Get selected methods
        index_name = self.selected_index
        ranker_name = self.selected_ranker
        
        if not index_name or not ranker_name:
            widget = self.query_one("#results", Static)
            widget.update("⚠ Please select both an INDEX and RANK method first!")
            return
        
        try:
            # Execute search with AND logic (require all terms)
            results, matched_terms_per_doc  = self.engine.search(
                query, 
                index_name, 
                ranker_name, 
                top_k=10,
            )
            
            # Display results
            widget = self.query_one("#results", Static)
            if not results:
                widget.update(f"No results found for: '{query}'\n(All query terms must match)")
            else:
                # Format results with snippets
                output_lines = []
                for rank, (doc_id, score, snippet) in enumerate(results, start=1):
                    doc = self.engine.collection[doc_id]
                    output_lines.append(f"{rank}. [{score:.4f}] {doc.title}")
                    output_lines.append(f"   ...{snippet}...")
                    if matched_terms_per_doc is not None:
                        output_lines.append(f"   Matched terms: {', '.join(sorted(matched_terms_per_doc.get(doc_id, [])))}")
                    output_lines.append("")
                widget.update("\n".join(output_lines))
        
        except Exception as e:
            widget = self.query_one("#results", Static)
            widget.update(f"❌ Error: {str(e)}")