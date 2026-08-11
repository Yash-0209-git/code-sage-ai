import os
import shutil
import subprocess
from typing import List, Dict, Any


class GitService:

    @staticmethod
    def scan_directory_files(repo_path: str, max_files: int = 5000) -> List[str]:
        if not os.path.exists(repo_path):
            raise FileNotFoundError(f"Path '{repo_path}' does not exist.")

        supported_extensions = {
            ".py", ".js", ".ts", ".jsx", ".tsx", ".java",
            ".cpp", ".hpp", ".c", ".h", ".cs", ".go", ".rs"
        }
        ignored_dirs = {
            ".git", "node_modules", "venv", ".venv", "__pycache__",
            "build", "dist", ".next", ".target", "bin", "obj"
        }

        file_list: List[str] = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ignored_dirs]
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in supported_extensions:
                    rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                    file_list.append(rel_path.replace("\\", "/"))
                    if len(file_list) >= max_files:
                        return file_list

        return file_list

    @staticmethod
    def read_file_content(repo_path: str, relative_file_path: str) -> str:
        full_path = os.path.join(repo_path, relative_file_path.replace("/", os.sep))
        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
