"""Shared base for Bonham Technologies' offline Python AI products.

Importing the package loads only the core dependencies: modules that need an extra (`store`,
`worker`, `api`, `s3`, `testing`) are imported by name, never from here.
"""

__version__ = "0.0.1"
