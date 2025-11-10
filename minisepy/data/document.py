from pathlib import Path
from typing import List, Optional


class Document:
    def __init__(self, content: str, title: Optional[str] = None, doc_id: Optional[int] = None, original_content: Optional[str] = None):
        self.content = content  # Preprocessed content for indexing
        self.original_content = original_content or content  # Original text for snippets
        self.title = title
        self.id = doc_id

    @classmethod
    def from_txt(cls, file_path: str, doc_id: Optional[int] = None):
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"No such file: {file_path}")
        content = path.read_text(encoding="utf-8")
        return cls(content=content, title=path.name, doc_id=doc_id, original_content=content)

    def __repr__(self):
        return f"Document(id={self.id}, title={self.title})"
    

class DocumentCollection:
    def __init__(self, documents: Optional[List[Document]] = None, name: str = None):
        self.documents = documents or []
        self.name = name
        
        for idx, doc in enumerate(self.documents):
            doc.id = idx
        
    @classmethod
    def from_folder(cls, folder_path: str, limit: Optional[int] = None, name: str = None):
        folder = Path(folder_path)
        if not folder.is_dir():
            raise NotADirectoryError(f"No such folder: {folder_path}")

        txt_files = list(folder.glob("*.txt"))
        if limit:
            txt_files = txt_files[:limit]

        documents = [Document.from_txt(f) for f in txt_files]
        return cls(documents)

    @classmethod
    def from_file_list(cls, file_list: list, name: str = None):
        documents = [Document.from_txt(f) for f in file_list]
        return cls(documents, name=name)

    def __len__(self):
        return len(self.documents)

    def __getitem__(self, idx):
        return self.documents[idx]

    def __iter__(self):
        return iter(self.documents)

    def __repr__(self):
        return f"DocumentCollection(name={self.name}, num_docs={self.__len__()})"

    def add(self, doc: Document):
        self.documents.append(doc)

    def ids(self):
        return [doc.id for doc in self.documents]