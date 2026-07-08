import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

import pytest  # noqa: E402

FIXTURES = REPO_ROOT / "data" / "fixtures"
STRINGER_INBOX = REPO_ROOT / "data" / "stringer_inbox"


@pytest.fixture
def fixtures():
    return FIXTURES


@pytest.fixture
def stringer_inbox():
    return STRINGER_INBOX


@pytest.fixture
def store():
    from corridor_intel.db import Store

    with Store(":memory:") as s:
        yield s
