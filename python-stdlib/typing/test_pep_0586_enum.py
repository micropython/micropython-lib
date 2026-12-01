# Typing runtime test - PEP 586
# https://peps.python.org/pep-0586/

import unittest
from typing import Union


class TestPep586EnumsAndExhaustiveness(unittest.TestCase):
    def test_status_enum_exhaustiveness(self):
        try:
            from enum import Enum
        except ImportError:
            self.skipTest("enum.Enum is not available")

        class Status(Enum):
            SUCCESS = 0
            INVALID_DATA = 1
            FATAL_ERROR = 2

        def parse_status(s: Union[str, Status]) -> None:
            if s is Status.SUCCESS:
                return None
            elif s is Status.INVALID_DATA:
                return None
            elif s is Status.FATAL_ERROR:
                return None
            else:
                return None

        for status in (Status.SUCCESS, Status.INVALID_DATA, Status.FATAL_ERROR, "unknown"):
            self.assertIsNone(parse_status(status))


if __name__ == "__main__":
    unittest.main()
