# Typing runtime test for module abc

import sys
import unittest


import abc


class TestAbcRuntime(unittest.TestCase):
    # Basic abc helpers should be callable.

    # ABC cache and abstract-method update helpers are typing placeholders.
    def test_abc_helper_functions(self):
        self.assertIsNone(abc.get_cache_token())

        class C(abc.ABC):
            @abc.abstractmethod
            def f(self): ...

        self.assertIsNone(abc.update_abstractmethods(C))

    # Abstract class pattern with concrete implementations should execute.
    def test_abstract_class_usage(self):
        class Shape(abc.ABC):
            @abc.abstractmethod
            def get_area(self): ...

        class Square(Shape):
            def __init__(self, side):
                self.side = side

            def get_area(self):
                return self.side * self.side

        sq = Square(5)
        self.assertEqual(sq.get_area(), 25)

    # MicroPython does not support a metaclass keyword in class definitions.
    def test_abcmeta_metaclass_not_supported(self):
        ns = {"ABCMeta": abc.ABCMeta}
        with self.assertRaises(TypeError):
            exec("class MyABC(metaclass=ABCMeta):\n    pass\n", ns)


if __name__ == "__main__":
    unittest.main()
