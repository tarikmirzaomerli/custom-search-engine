import json
import os
from pathlib import Path
from typing import List, Optional, Union

from search_engine.models.document import Document


class DocumentLoader:
    """
    Parses and ingests documents from files (.txt, .md, .json) and directories.
    Assigns unique, sequential integer doc_ids to loaded documents.
    """

    SUPPORTED_EXTENSIONS = {".txt", ".md", ".json"}

    def __init__(self) -> None:
        self._next_doc_id = 1

    def reset_counter(self, start_id: int = 1) -> None:
        """Resets the auto-incrementing document ID counter."""
        self._next_doc_id = start_id

    def load_file(
        self, file_path: Union[str, Path], doc_id: Optional[int] = None
    ) -> List[Document]:
        """
        Loads a single document file. Supports .txt, .md, and .json.
        Returns a list of Document objects (JSON files may yield multiple docs).
        """
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"File not found: {path}")

        ext = path.suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format '{ext}'. Supported formats: {self.SUPPORTED_EXTENSIONS}"
            )

        if doc_id is None:
            doc_id = self._next_doc_id

        if ext == ".json":
            return self._parse_json(path, doc_id)
        elif ext == ".md":
            doc = self._parse_markdown(path, doc_id)
            return [doc]
        elif ext == ".txt":
            doc = self._parse_txt(path, doc_id)
            return [doc]
        
        return []

    def load_directory(self, dir_path: Union[str, Path]) -> List[Document]:
        """
        Recursively scans a directory and loads all supported document files (.txt, .md, .json).
        Auto-assigns sequential doc_ids starting from 1.
        """
        path = Path(dir_path)
        if not path.is_dir():
            raise NotADirectoryError(f"Directory not found: {path}")

        documents: List[Document] = []
        
        # Sort paths to ensure deterministic document ID assignment
        all_files = sorted(
            [p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in self.SUPPORTED_EXTENSIONS]
        )

        for file_p in all_files:
            try:
                docs = self.load_file(file_p, doc_id=self._next_doc_id)
                documents.extend(docs)
                self._next_doc_id += len(docs)
            except Exception as e:
                print(f"[Warning] Failed to load {file_p}: {e}")

        return documents

    def _parse_json(self, path: Path, start_doc_id: int) -> List[Document]:
        """Parses a JSON file containing either a single document dict or a list of document dicts."""
        content_text = self._read_text_file(path)
        data = json.loads(content_text)

        documents: List[Document] = []
        if isinstance(data, dict):
            items = [data]
        elif isinstance(data, list):
            items = data
        else:
            raise ValueError(f"JSON content in {path} must be an object or array of objects.")

        current_id = start_doc_id
        for idx, item in enumerate(items):
            title = item.get("title") or item.get("name") or path.stem.replace("_", " ").title()
            content = item.get("content") or item.get("body") or item.get("text") or ""
            metadata = item.get("metadata", {})
            metadata.setdefault("file_path", str(path))
            metadata.setdefault("format", "json")
            if "category" in item:
                metadata["category"] = item["category"]

            doc = Document(
                doc_id=current_id,
                title=title,
                content=content,
                metadata=metadata,
            )
            documents.append(doc)
            current_id += 1

        return documents

    def _parse_markdown(self, path: Path, doc_id: int) -> Document:
        """Parses a Markdown file, extracting title from header if available."""
        raw_text = self._read_text_file(path)
        lines = raw_text.splitlines()

        title = path.stem.replace("_", " ").title()
        content_lines = []

        # Simple header parsing: if first non-empty line starts with '# ', use as title
        found_title = False
        for line in lines:
            stripped = line.strip()
            if not found_title and stripped.startswith("# "):
                title = stripped[2:].strip()
                found_title = True
            else:
                content_lines.append(line)

        content = "\n".join(content_lines).strip()
        metadata = {
            "file_path": str(path),
            "format": "markdown",
            "category": path.parent.name if path.parent != path.root else "general",
        }

        return Document(
            doc_id=doc_id,
            title=title,
            content=content,
            metadata=metadata,
        )

    def _parse_txt(self, path: Path, doc_id: int) -> Document:
        """Parses a plain text file."""
        raw_text = self._read_text_file(path)
        lines = raw_text.splitlines()
        
        # Use first non-empty line or file name as title
        title = path.stem.replace("_", " ").title()
        content = raw_text.strip()

        metadata = {
            "file_path": str(path),
            "format": "txt",
            "category": path.parent.name if path.parent != path.root else "general",
        }

        return Document(
            doc_id=doc_id,
            title=title,
            content=content,
            metadata=metadata,
        )

    @staticmethod
    def _read_text_file(path: Path) -> str:
        """Attempts to read text with UTF-8, falling back to Latin-1 if needed."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            with open(path, "r", encoding="latin-1") as f:
                return f.read()
