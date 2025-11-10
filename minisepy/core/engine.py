from minisepy.core.index import INDEX_MODULES
from minisepy.core.rank import RANK_MODULES

class SearchEngine:
    def __init__(self, corpus_path):
        self.corpus_path = corpus_path
        self.indexers = set()
        self.rankers = set()
        self.components = {}

        self.build_indexers()
        
    def add_index(self, name):
        if name not in INDEX_MODULES:
            raise ValueError(f"Unknown index type '{name}'")
        self.indexers.add(name)

    def add_ranker(self, name):
        if name not in RANK_MODULES:
            raise ValueError(f"Unknown ranking type '{name}'")
        self.rankers.add(name)

    def rem_index(self, name):
        if name not in self.indexers:
            raise ValueError(f"Index '{name}' unknown to SearchEngine")
        self.indexers.remove(name)

    def rem_ranker(self, name):
        if name not in self.rankers:
            raise ValueError(f"Ranker '{name}' unknown to SearchEngine")
        self.rankers.remove(name)

    def build_indexers(self):
        for name in self.indexers:
            print(f"🔧 Building index: {name}")
            cls = self._import_class(self.index_modules[name])
            inst = cls()
            inst.build(self.corpus_path)
            self.components[name] = inst

        for name in self.rankers:
            print(f"⚖️  Enabling ranking: {name}")
            cls = self._import_class(self.rank_modules[name])
            self.components[name] = cls()

    def _import_class(self, dotted_path):
        module_name, class_name = dotted_path.rsplit(".", 1)
        module = __import__(module_name, fromlist=[class_name])
        return getattr(module, class_name)
