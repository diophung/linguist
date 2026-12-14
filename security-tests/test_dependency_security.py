"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import xml.etree.ElementTree as ET
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def maven(path, key):
    project = ET.parse(ROOT / path)
    if key.endswith(".version"):
        return [node.text.strip() for node in project.findall(f".//{{*}}properties/{{*}}{key}")]
    return [dep.findtext("{*}version").strip()
            for dep in project.findall(".//{*}dependency")
            if dep.findtext("{*}artifactId") == key and dep.findtext("{*}version")]


class DependencySecurity(unittest.TestCase):
    def test_spring_version(self):
        values = maven("samples/Maven POM/filenames/pom.xml", "spring.version")
        self.assertTrue(values, "Missing  spring.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("6.0.0"))

    def test_hibernate_version(self):
        values = maven("samples/Maven POM/filenames/pom.xml", "hibernate.version")
        self.assertTrue(values, "Missing  hibernate.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("5.3.20.Final"))

    def test_junit_version(self):
        values = maven("samples/Maven POM/filenames/pom.xml", "junit.version")
        self.assertTrue(values, "Missing  junit.version")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.13.2"))


if __name__ == "__main__":
    unittest.main()
