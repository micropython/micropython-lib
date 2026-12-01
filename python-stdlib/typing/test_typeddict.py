# TypedDict runtime parity checks from the notebook scenarios.

from typing import TypedDict

import unittest
from typing import TypedDict, TypeVar


class TestTypingTypedDictRuntime(unittest.TestCase):
    # Basic TypedDict-like construction path.
    def test_typed_dict_construction_and_access(self):
        class Movie(TypedDict):
            name: str
            year: int

        movie = Movie(name="Blade Runner", year=1982)
        self.assertTrue(isinstance(movie, dict))
        self.assertEqual(movie["name"], "Blade Runner")
        self.assertEqual(movie["year"], 1982)

    # TypedDict subclasses are ordinary dict subclasses, without structural checks.
    def test_typed_dict_isinstance_runtime_cpydiff(self):
        class Movie(TypedDict):
            name: str
            year: int

        movie = {"name": "Blade Runner", "year": 1982}
        self.assertFalse(isinstance(movie, Movie))
        self.assertTrue(isinstance(Movie(movie), Movie))
        # TODO: document using cpy-diff
        # CPython : raise TypeError('TypedDict does not support instance and class checks')
        # MicroPython: No error : isinstance(movie, Movie) returns True

    # Example of this static-analysis pattern; runtime call path should still execute.
    def test_typevar_bound_typed_dict_runtime_path(self):
        T = TypeVar("T", bound=TypedDict)
        self.assertEqual(T, "T")


if __name__ == "__main__":
    unittest.main()
