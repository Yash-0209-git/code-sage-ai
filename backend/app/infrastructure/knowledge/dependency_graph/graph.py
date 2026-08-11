from dataclasses import dataclass, field
from typing import Dict, List, Set


@dataclass
class DependencyEdge:
    source_file: str
    target_module: str


class DependencyGraph:

    def __init__(self):
        self.adj_list: Dict[str, Set[str]] = {}

    def add_dependency(self, source_file: str, target_module: str):
        if source_file not in self.adj_list:
            self.adj_list[source_file] = set()
        self.adj_list[source_file].add(target_module)

    def get_dependencies(self, source_file: str) -> List[str]:
        return list(self.adj_list.get(source_file, []))

    def to_dict(self) -> Dict[str, List[str]]:
        return {k: sorted(list(v)) for k, v in self.adj_list.items()}
