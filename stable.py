"""
STABLE registry — only finalised, signed-off sections.
To show this set instead of dev, change app.py's `import dev as registry`
to `import stable as registry`.
"""
from sections import overview

SECTIONS = [
    overview,
]
