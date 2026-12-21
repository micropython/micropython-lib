# Typing runtime test - PEP 589
# Python 3.8
# PEP 589 - TypedDict
# https://peps.python.org/topic/typing/
# https://peps.python.org/pep-0589/
# https://typing.python.org/en/latest/spec/typeddict.html#typeddict

from typing import TYPE_CHECKING

import unittest

from typing import TypedDict
from typing import NotRequired


class TestPep589ClassBasedSyntax(unittest.TestCase):
    # Class-based TypedDict definitions parse and instantiate at runtime.
    def test_class_based_typeddict_definition(self):
        class Movie(TypedDict):
            name: str
            year: int

        class EmptyDict(TypedDict):
            pass

        movie: Movie = {"name": "Blade Runner", "year": 1982}
        self.assertEqual(movie["name"], "Blade Runner")


class TestPep589UsingTypedDictTypes(unittest.TestCase):
    # Function accepting a TypedDict accepts a plain dict at runtime.
    def test_typed_dict_function_argument(self):
        class Movie(TypedDict):
            name: str
            year: int

        def record_movie(movie: Movie) -> None: ...

        record_movie({"name": "Blade Runner", "year": 1982})

        movie: Movie
        movie = {"name": "Blade Runner", "year": 1982}
        self.assertEqual(movie["year"], 1982)


class TestPep589TotalityAndOptionalKeys(unittest.TestCase):
    # MicroPython class definitions do not accept TypedDict keyword options.
    def test_typeddict_total_true(self):
        with self.assertRaises(TypeError):

            class MovieTotal(TypedDict, total=True):
                name: str
                year: int

    # MicroPython class definitions do not accept TypedDict keyword options.
    def test_typeddict_total_false(self):
        with self.assertRaises(TypeError):

            class MoviePartial(TypedDict, total=False):
                name: str
                year: int


class TestPep589InheritanceMix(unittest.TestCase):
    # Single inheritance from TypedDict with new fields should work at runtime.
    def test_point2d_typed_dict(self):
        class Point2D(TypedDict):
            x: int
            y: int

        p2: Point2D = {"x": 1, "y": 2}
        self.assertEqual(p2["x"], 1)

    # MicroPython class definitions do not accept TypedDict keyword options.
    def test_point3d_total_false_subclass(self):
        class Point2D(TypedDict):
            x: int
            y: int

        with self.assertRaises(TypeError):

            class Point3D(Point2D, total=False):
                z: int


class TestPep589RuntimeIsInstance(unittest.TestCase):
    # TypedDict aliases dict: isinstance uses normal subclass identity.
    def test_typeddict_isinstance_check(self):
        class Movie(TypedDict):
            name: str
            year: int

        movie: Movie = {"name": "Blade Runner", "year": 1982}
        self.assertFalse(isinstance(movie, Movie))
        self.assertTrue(isinstance(Movie(movie), Movie))


class TestPep589FunctionalSyntax(unittest.TestCase):
    # The dict alias does not implement the functional TypedDict factory.
    def test_functional_typeddict_construction(self):
        with self.assertRaises(TypeError):
            TypedDict("MovieAlt", {"name": str, "year": int})

    # The functional TypedDict factory with total=False is unsupported.
    def test_functional_typeddict_constructor_kwargs(self):
        with self.assertRaises(TypeError):
            TypedDict("MovieAlt2", {"name": str, "year": int}, total=False)


class TestPep589InheritanceExamples(unittest.TestCase):
    # Subclassing a TypedDict with additional fields should not raise at runtime.
    def test_book_based_movie_inherits_movie(self):
        class Movie(TypedDict):
            name: str
            year: int

        class BookBasedMovie(Movie):
            based_on: str

    # Multiple dict-derived bases have incompatible instance layouts.
    def test_multiple_inheritance_typed_dicts(self):
        class X(TypedDict):
            x: int

        class Y(TypedDict):
            y: str

        with self.assertRaises(TypeError):

            class XYZ(X, Y):
                z: bool


class TestPep589TotalityWithRequiredNotRequired(unittest.TestCase):
    # MicroPython class definitions do not accept TypedDict keyword options.
    def test_movie_mix_with_total_false(self):
        class _MovieBase(TypedDict):
            title: str

        with self.assertRaises(TypeError):

            class MovieMix(_MovieBase, total=False):
                year: int

    # NotRequired field equivalent of total=False should run at runtime.
    def test_movie_mix2_with_notrequired(self):
        class _MovieBase(TypedDict):
            title: str

        # equivalent to marking year as NotRequired
        class MovieMix2(_MovieBase):
            year: NotRequired[int]

        instance: MovieMix2 = {"title": "X"}  # type: ignore
        self.assertEqual(instance["title"], "X")


class TestPep589AnnotatedReadOnly(unittest.TestCase):
    # ReadOnly[List[str]] is a typing-only marker; runtime mutation still works.
    def test_band_with_readonly_members(self):
        from typing import ReadOnly

        class Band(TypedDict):
            name: str
            members: ReadOnly[list[str]]

        blur: Band = {"name": "blur", "members": []}
        blur["name"] = "Blur"
        # the following would be a type-checker error (but allowed at runtime):
        blur["members"] = ["Daemon Albarn"]  # type: ignore
        blur["members"].append("Daemon Albarn")
        self.assertEqual(len(blur["members"]), 2)


class TestPep589ExtraItemsAndClosed(unittest.TestCase):
    # MicroPython class definitions do not accept TypedDict keyword options.
    def test_typeddict_extra_items_int(self):
        with self.assertRaises(TypeError):

            class MovieExtra(TypedDict, extra_items=int):
                name: str

    # MicroPython class definitions do not accept TypedDict keyword options.
    def test_typeddict_closed_true(self):
        with self.assertRaises(TypeError):

            class MovieClosed(TypedDict, closed=True):
                name: str
        # Should be runtime error per ctor semantics


class TestPep589MappingInteraction(unittest.TestCase):
    # MicroPython class definitions do not accept TypedDict keyword options.
    def test_intdict_extra_items_and_clear(self):
        with self.assertRaises(TypeError):

            class IntDict(TypedDict, extra_items=int):
                pass


if __name__ == "__main__":
    unittest.main()
