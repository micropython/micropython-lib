import gzip
import unittest


class TestPositionalOnly(unittest.TestCase):
    def test_open(self):
        with self.assertRaises(TypeError):
            gzip.open(filename="/__gzip_signature_check__.gz")
        with self.assertRaises(TypeError):
            gzip.open("/__gzip_signature_check__.gz", mode="rb")

    def test_decompress(self):
        data = bytes.fromhex("1f8b08000000000002ffcb48cdc9c9070086a6103605000000")
        self.assertEqual(gzip.decompress(data), b"hello")
        with self.assertRaises(TypeError):
            gzip.decompress(data=data)

    @unittest.skipUnless(hasattr(gzip, "compress"), "compression unavailable")
    def test_compress(self):
        self.assertEqual(gzip.decompress(gzip.compress(b"hello")), b"hello")
        with self.assertRaises(TypeError):
            gzip.compress(data=b"hello")


if __name__ == "__main__":
    unittest.main()
