"""Pure point-to-point search algorithms and common interfaces."""

from .problem import SearchProblem
from .registry import REGISTRY, canonical_algorithm_id, get_algorithm
from .result import SearchOptions, SearchResult, TerminationReason

__all__ = ["REGISTRY", "SearchOptions", "SearchProblem", "SearchResult", "TerminationReason",
           "canonical_algorithm_id", "get_algorithm"]
