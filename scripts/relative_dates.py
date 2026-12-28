"""
Relative release dates for test manifests.
"""

import re
from datetime import datetime, timedelta, timezone


def resolve_relative_dates(text):
    """Replace each "N days ago" in the text with the UTC timestamp of that moment."""
    now = datetime.now(timezone.utc)

    def to_timestamp(match):
        return (now - timedelta(days=int(match.group(1)))).strftime('%Y-%m-%dT%H:%M:%SZ')

    return re.sub(r'\b(\d+) days ago\b', to_timestamp, text)
