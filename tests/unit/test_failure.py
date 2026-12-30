import unittest


class TestFailure(unittest.TestCase):

    def test_will_fail(self):
        self.assertEqual(1, 2, "This test is supposed to fail")


if __name__ == "__main__":
    unittest.main()
