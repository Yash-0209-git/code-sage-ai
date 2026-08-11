from typing import Dict, List, Set


class CallGraph:

    def __init__(self):
        self.calls: Dict[str, Set[str]] = {}

    def add_call(self, caller_symbol: str, callee_symbol: str):
        if caller_symbol not in self.calls:
            self.calls[caller_symbol] = set()
        self.calls[caller_symbol].add(callee_symbol)

    def get_callees(self, caller_symbol: str) -> List[str]:
        return list(self.calls.get(caller_symbol, []))

    def to_dict(self) -> Dict[str, List[str]]:
        return {k: sorted(list(v)) for k, v in self.calls.items()}
