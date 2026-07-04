"""Tests for csvstat core."""

import os
import tempfile
import unittest

from csvstat.core import analyze_csv, detect_type


class TestDetectType(unittest.TestCase):
    def test_integers(self):
        self.assertEqual(detect_type(["1", "2", "3", "42"]), "integer")

    def test_floats(self):
        self.assertEqual(detect_type(["1.5", "2.7", "3.14"]), "float")

    def test_booleans(self):
        self.assertEqual(detect_type(["true", "false", "True", "False"]), "boolean")

    def test_dates(self):
        self.assertEqual(detect_type(["2024-01-15", "2023-06-20"]), "date")

    def test_strings(self):
        self.assertEqual(detect_type(["hello", "world", "foo"]), "string")

    def test_empty(self):
        self.assertEqual(detect_type([]), "string")


class TestAnalyzeCSV(unittest.TestCase):
    def _write_csv(self, content):
        fd, path = tempfile.mkstemp(suffix=".csv")
        with os.fdopen(fd, "w") as f:
            f.write(content)
        return path

    def test_basic_analysis(self):
        path = self._write_csv("name,age,salary\nAlice,30,50000\nBob,25,60000\nCharlie,35,70000\n")
        try:
            stats = analyze_csv(path)
            self.assertEqual(len(stats), 3)
            self.assertEqual(stats[0]["name"], "name")
            self.assertEqual(stats[0]["type"], "string")
            self.assertEqual(stats[0]["total"], 3)
            self.assertEqual(stats[1]["name"], "age")
            self.assertEqual(stats[1]["type"], "integer")
            self.assertEqual(stats[1]["min"], 25)
            self.assertEqual(stats[1]["max"], 35)
        finally:
            os.unlink(path)

    def test_null_counting(self):
        path = self._write_csv("a,b\n1,hello\n,world\n3,\n")
        try:
            stats = analyze_csv(path)
            self.assertEqual(stats[0]["nulls"], 1)
            self.assertEqual(stats[1]["nulls"], 1)
        finally:
            os.unlink(path)

    def test_column_filter(self):
        path = self._write_csv("x,y,z\n1,2,3\n4,5,6\n")
        try:
            stats = analyze_csv(path, columns=["x", "z"])
            self.assertEqual(len(stats), 2)
            self.assertEqual(stats[0]["name"], "x")
            self.assertEqual(stats[1]["name"], "z")
        finally:
            os.unlink(path)

    def test_unique_count(self):
        path = self._write_csv("val\na\nb\na\nc\nb\na\n")
        try:
            stats = analyze_csv(path)
            self.assertEqual(stats[0]["unique"], 3)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
