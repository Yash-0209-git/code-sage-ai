from dataclasses import dataclass
from typing import List


@dataclass
class CodeChunk:
    chunk_id: str
    file_path: str
    start_line: int
    end_line: int
    content: str
    symbol_name: str | None = None


class CodeChunker:

    @staticmethod
    def chunk_file(file_path: str, content: str, chunk_size_lines: int = 50) -> List[CodeChunk]:
        lines = content.splitlines()
        chunks: List[CodeChunk] = []

        if not lines:
            return chunks

        total_lines = len(lines)
        start = 0
        chunk_idx = 0

        while start < total_lines:
            end = min(start + chunk_size_lines, total_lines)
            chunk_content = "\n".join(lines[start:end])
            chunk_id = f"{file_path}#chunk-{chunk_idx}"

            chunks.append(CodeChunk(
                chunk_id=chunk_id,
                file_path=file_path,
                start_line=start + 1,
                end_line=end,
                content=chunk_content
            ))

            start = end
            chunk_idx += 1

        return chunks
