from pathlib import Path
from datetime import date
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import protected_asset_diff as guard


def test_promotion_shaped_master_archive_move_passes():
    before = {
        "Master/logos/CCG/Example.png": ("100644", "old-master"),
        "Archive/logos/CCG/Prior.png": ("100644", "old-archive"),
        "Unused/logos/Example.png": ("100644", "unused"),
        "Transfer/logos/CCG/Example.png": ("100644", "transfer"),
    }
    after = {
        "Master/logos/CCG/Example.png": ("100644", "transfer"),
        f"Archive/logos/CCG/Example {date.today().isoformat()}.png": ("100644", "old-master"),
        "Archive/logos/CCG/Prior.png": ("100644", "old-archive"),
        "Unused/logos/Example.png": ("100644", "unused"),
    }
    assert guard.validate(before, after)


@pytest.mark.parametrize("after", [
    {},
    {"Master/A.png": ("100644", "changed")},
    {"Archive/A.png": ("100644", "changed")},
    {"Unused/A.png": ("100644", "changed")},
])
def test_protected_edit_requires_preservation(after):
    before = {"Master/A.png": ("100644", "old"),
              "Archive/A.png": ("100644", "archive"),
              "Unused/A.png": ("100644", "unused")}
    with pytest.raises(ValueError, match="Protected Asset files"):
        guard.validate(before, after)
