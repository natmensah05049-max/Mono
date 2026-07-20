import os
import json
import shutil
from typing import List, Optional, Dict, Any


class FileManager:
    """Basic file management for MONO."""

    def __init__(self, base_path: str = "."):
        self.base_path = os.path.abspath(base_path)

    def _resolve(self, path: str) -> str:
        return os.path.abspath(os.path.join(self.base_path, path)) if not os.path.isabs(path) else path

    def list_dir(self, path: str = ".") -> List[str]:
        target = self._resolve(path)
        if not os.path.exists(target):
            return []
        return os.listdir(target)

    def read_file(self, path: str, encoding: str = "utf-8") -> Optional[str]:
        target = self._resolve(path)
        try:
            with open(target, "r", encoding=encoding) as f:
                return f.read()
        except Exception:
            return None

    def write_file(self, path: str, content: str, encoding: str = "utf-8") -> bool:
        target = self._resolve(path)
        try:
            os.makedirs(os.path.dirname(target) if os.path.dirname(target) else self.base_path, exist_ok=True)
            with open(target, "w", encoding=encoding) as f:
                f.write(content)
            return True
        except Exception:
            return False

    def delete_file(self, path: str) -> bool:
        target = self._resolve(path)
        try:
            if os.path.isfile(target):
                os.remove(target)
                return True
            return False
        except Exception:
            return False

    def search(self, keyword: str, root: str = ".") -> List[str]:
        target = self._resolve(root)
        results = []
        try:
            for dirpath, _, filenames in os.walk(target):
                for fname in filenames:
                    if keyword.lower() in fname.lower():
                        results.append(os.path.join(dirpath, fname))
        except Exception:
            pass
        return results

    def file_exists(self, path: str) -> bool:
        return os.path.isfile(self._resolve(path))
