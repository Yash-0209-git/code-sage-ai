from backend.app.infrastructure.embeddings.chunker import CodeChunk, CodeChunker
from backend.app.infrastructure.knowledge.indexer.code_indexer import CodeIndexer
from backend.app.infrastructure.vectorstore.in_memory_store import InMemoryVectorStore


def test_code_chunker_and_vector_store():
    sample_content = "\n".join([f"line_{i} = {i}" for i in range(120)])
    chunks = CodeChunker.chunk_file("sample.py", sample_content, chunk_size_lines=50)

    assert len(chunks) == 3
    assert chunks[0].start_line == 1
    assert chunks[0].end_line == 50

    vstore = InMemoryVectorStore()
    for c in chunks:
        vstore.add_chunk(c)

    results = vstore.search("line_10", top_k=2)
    assert len(results) > 0
    top_chunk, score = results[0]
    assert top_chunk.file_path == "sample.py"


def test_code_indexer_directory(tmp_path):
    # Create temp repository files
    py_file = tmp_path / "main.py"
    py_file.write_text("import os\n\ndef helper():\n    pass\n\ndef main():\n    helper()", encoding="utf-8")

    js_file = tmp_path / "index.js"
    js_file.write_text("import axios from 'axios';\nfunction fetchData() {}", encoding="utf-8")

    indexer = CodeIndexer()
    res = indexer.index_repository(str(tmp_path))

    assert res["total_files_scanned"] == 2
    assert res["files_parsed"] == 2
    assert res["total_symbols"] >= 3
    assert "main.py" in res["dependency_graph"]
