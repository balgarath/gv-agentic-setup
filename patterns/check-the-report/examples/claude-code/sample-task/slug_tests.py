"""The implementer's own tests. Run: python -m unittest slug_tests"""
import unittest

from slug import slugify


class SlugTests(unittest.TestCase):
    def test_lower_case(self):
        self.assertEqual(slugify("Hello"), "hello")

    def test_runs_become_one_hyphen(self):
        self.assertEqual(slugify("a  &  b"), "a-b")

    def test_no_hyphen_at_the_ends(self):
        self.assertEqual(slugify("  Hello, world!  "), "hello-world")

    def test_empty_title(self):
        self.assertEqual(slugify(""), "")


if __name__ == "__main__":
    unittest.main()
