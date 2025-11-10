from minisepy.core.index import INDEX_MODULES
from minisepy.core.rank import RANK_MODULES
from minisepy.globals import log
from minisepy.data import (
    Document, 
    DocumentCollection,
    preprocess_text,
)

class MiniSearchEngine:
    def __init__(self, index=None, rank=None, collection: DocumentCollection = None):
        if not index or not rank:
            raise ValueError("MiniSearchEngine requires both --index and --rank arguments.")
        self.indexers = set(index)
        self.rankers = set(rank)
        self.collection = collection if collection else DocumentCollection()
        self.components = {}
        self._dirty = collection is None
        self._validate_modules()
        if collection:
            self.realize(force=True)
    
    def add_document(self, document: Document):
        self.collection.documents.append(document)
        self._dirty = True
    
    def add_collection(self, other_collection: DocumentCollection):
        self.collection.documents.extend(other_collection.documents)
        self._dirty = True
    
    def clear_documents(self):
        self.collection = DocumentCollection()
        self._dirty = True
    
    def realize(self, force=False):
        if not self._dirty and not force:
            log.info("SearchEngine is up-to-date. No rebuild needed.")
            return
        if len(self.collection) == 0:
            log.warning("No documents available — skipping build.")
            return
        log.info("Rebuilding indexers and rankers...")
        self.components.clear()
        self.build_indexers()
        self._dirty = False
        log.info("Build complete.")
    
    def _validate_modules(self):
        for name in self.indexers:
            if name not in INDEX_MODULES:
                raise ValueError(f"Unknown index type '{name}'. Available: {list(INDEX_MODULES.keys())}")
        for name in self.rankers:
            if name not in RANK_MODULES:
                raise ValueError(f"Unknown rank type '{name}'. Available: {list(RANK_MODULES.keys())}")
    
    def build_indexers(self):
        for name in self.indexers:
            log.info(f"Building index: {name}")
            cls = self._import_class(INDEX_MODULES[name])
            inst = cls()
            inst.build(self.collection)
            self.components[name] = inst
            
        for name in self.rankers:
            log.info(f"Using ranking: {name}")
            cls = self._import_class(RANK_MODULES[name])
            self.components[name] = cls()
    
    def _import_class(self, dotted_path):
        module_name, class_name = dotted_path.rsplit(".", 1)
        module = __import__(module_name, fromlist=[class_name])
        return getattr(module, class_name)
    
    def search(self, query: str, index_name: str, ranker_name: str, top_k: int = 10):
        if self._dirty:
            log.warning("SearchEngine has pending changes. Call realize() first.")
            self.realize()
        
        # Validate components
        if index_name not in self.components:
            raise ValueError(f"Indexer '{index_name}' not found. Available: {list(self.indexers)}")
        if ranker_name not in self.components:
            raise ValueError(f"Ranker '{ranker_name}' not found. Available: {list(self.rankers)}")
        
        indexer = self.components[index_name]
        ranker = self.components[ranker_name]
        
        # Search and rank        
        doc_ids, matched_terms_per_doc = indexer.search(query)
        ranked_results = ranker.rank(
            query,
            doc_ids,
            self.collection,
            matched_terms_per_doc=matched_terms_per_doc
        )

        return ranked_results[:top_k], matched_terms_per_doc
    
    def __len__(self):
        return len(self.collection)
    
    def __repr__(self):
        return f"MiniSearchEngine(index={self.indexers}, rank={self.rankers}, num_docs={self.__len__()})"