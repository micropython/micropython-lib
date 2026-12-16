# Typing runtime test - PEP 560
# Python 3.7
# PEP 560 - Type Hinting Generics In Standard Collections

from typing import TYPE_CHECKING

import unittest


class TestPep560ClassGetItem(unittest.TestCase):
    # Specification: __class_getitem__ basic behavior on instances.
    def test_instance_getitem_on_user_class(self):
        class MyList:
            def __getitem__(self, index):
                return index + 1

            def __class_getitem__(cls, item):
                return f"{cls.__name__}[{item.__name__}]"

        class MyOtherList(MyList):
            pass

        self.assertEqual(MyList()[0], 1)

    # MicroPython does not implement subscription through __class_getitem__.
    def test_class_getitem_on_user_class(self):
        class MyList:
            def __getitem__(self, index):
                return index + 1

            def __class_getitem__(cls, item):
                return cls

        class MyOtherList(MyList):
            pass

        self.assertEqual(MyOtherList()[0], 1)
        with self.assertRaises(TypeError):
            MyList[int]
        with self.assertRaises(TypeError):
            MyOtherList[int]


class TestPep560MroEntries(unittest.TestCase):
    # GenericAlias-style bases are blocked at user-class subscription.
    def test_generic_alias_mro_entries(self):
        class GenericAlias:
            def __init__(self, origin, item):
                self.origin = origin
                self.item = item

            def __mro_entries__(self, bases):
                return (self.origin,)

        class NewList:
            def __class_getitem__(cls, item):
                return GenericAlias(cls, item)

        # Subscription fails before __mro_entries__ can be used as a class base.
        with self.assertRaises(TypeError):
            NewList[int]

        # Not sure these make sense to test
        # self.assertEqual(Tokens.__bases__, (NewList,))
        # self.assertEqual(Tokens.__orig_bases__, (NewList[int],))


if __name__ == "__main__":
    unittest.main()
