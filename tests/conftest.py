from pathlib import Path
import pytest
from dirsearch import load_listings

DATA = Path(__file__).resolve().parents[1] / "data" / "listings.json"


@pytest.fixture()
def listings():
    return load_listings(DATA)
