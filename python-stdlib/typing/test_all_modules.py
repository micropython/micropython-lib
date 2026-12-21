# Typing runtime test - probe module availability
# test import only

import collections
import sys
import unittest


from typing import TYPE_CHECKING


class TestModuleIncluded(unittest.TestCase):
    def test_typing(self):
        import typing

        self.assertIsNotNone(typing)

    def test_typing_extensions(self):
        import typing_extensions

        self.assertIsNotNone(typing_extensions)

    def test_future(self):
        import __future__

        self.assertIsNotNone(__future__)

    def test_abc(self):
        import abc

        self.assertIsNotNone(abc)

    def test_collections(self):
        import collections

        self.assertIsNotNone(collections)

    def test_collections_abc(self):
        import collections.abc

        self.assertIsNotNone(collections.abc)


if __name__ == "__main__":
    unittest.main()
