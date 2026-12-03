import unittest
import zlib


class TestPositionalOnly(unittest.TestCase):
    def test_decompress(self):
        data = bytes.fromhex("789ccb48cdc9c90700062c0215")
        # positional only
        with self.assertRaises(TypeError):
            zlib.decompress(data=data)
        # positional or keyword
        self.assertEqual(zlib.decompress(data), b"hello")
        self.assertEqual(zlib.decompress(data, 15), b"hello")
        self.assertEqual(zlib.decompress(data, wbits=0), b"hello")

    @unittest.skipUnless(hasattr(zlib, "compress"), "compression unavailable")
    def test_compress(self):
        # positional only
        with self.assertRaises(TypeError):
            zlib.compress(data=b"hello")
        # positional or keyword
        self.assertEqual(zlib.decompress(zlib.compress(b"hello")), b"hello")
        self.assertEqual(zlib.decompress(zlib.compress(b"hello", 15), 15), b"hello")
        self.assertEqual(zlib.decompress(zlib.compress(b"hello", 15), wbits=15), b"hello")

if __name__ == "__main__":
    unittest.main()
