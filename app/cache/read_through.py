from __future__ import annotations

from collections.abc import Callable


class CandidateCache:
    def __init__(self) -> None:
        self._values: dict[str, object] = {}

    def get_or_load(self, candidate_id: str, loader: Callable[[], object]) -> object:
        if candidate_id not in self._values:
            self._values[candidate_id] = loader()
        return self._values[candidate_id]

    def invalidate(self, candidate_id: str) -> None:
        self._values.pop(candidate_id, None)
