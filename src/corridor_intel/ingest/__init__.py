"""Ingest connectors: one module per source family, all producing model records.

Each connector reads a local file or directory and returns validated records.
v0 works from files exported/scraped out-of-band; live fetchers replace the
file step later without changing the store or briefing layers.
"""

from . import customs, licenses, news, prices, satellite, stringer  # noqa: F401
