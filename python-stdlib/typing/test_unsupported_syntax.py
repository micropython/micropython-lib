# Additional typing spec coverage for runtime behavior and known unsupported parts.
# Spec index: https://typing.python.org/en/latest/spec/

import typing

import sys
import unittest


class TestTypingUnsupportedRuntime(unittest.TestCase):
    # NewType returns the original class rather than a distinct callable object.
    def test_newtype_class_semantics_runtime_difference(self):
        UserId = typing.NewType("UserId", int)
        self.assertIs(UserId, int)
        self.assertIs(type(UserId), type)
        self.assertEqual(UserId(7), 7)
        # CPython : type(UserId) -> <class 'typing.NewType'>
        # MicroPython : type(UserId) -> <class 'type'>


class TestPython312Syntax(unittest.TestCase):
    # MicroPython does not parse the Python 3.12 type statement.
    def test_type_statement(self):
        with self.assertRaises(SyntaxError):
            exec("type Point = tuple[float, float]\n", {})

    # MicroPython does not parse Python 3.12 type parameter syntax.
    def test_type_parameter_syntax(self):
        code = (
            "from collections.abc import Sequence\n"
            "def first[T](l: Sequence[T]) -> T:\n"
            "    return l[0]\n"
        )
        with self.assertRaises(SyntaxError):
            exec(code, {})


if __name__ == "__main__":
    unittest.main()
