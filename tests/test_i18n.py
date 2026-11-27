# Every string key has both languages, non-empty.
from app.i18n import STRINGS


def test_all_keys_bilingual():
    missing = [k for k, v in STRINGS.items() if not v.get('ar') or not v.get('en')]
    assert not missing, missing
