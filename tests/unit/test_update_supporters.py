import importlib.util
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "update_supporters", Path(__file__).resolve().parents[2] / "scripts" / "update_supporters.py"
)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)

README = f"# Title\n\n{mod.START}\nold\n{mod.END}\n\nrest\n"


def test_iter_supports_follows_pagination():
    pages = {
        1: {"data": [{"payer_email": "a@x"}], "current_page": 1, "last_page": 2},
        2: {"data": [{"payer_email": "b@x"}], "current_page": 2, "last_page": 2},
    }
    assert len(list(mod.iter_supports(pages.__getitem__))) == 2


def test_count_distinct_supporters_without_refunds():
    supports = [
        {"payer_email": "A@x"},
        {"payer_email": "a@x"},  # same person, second coffee
        {"payer_email": "b@x", "is_refunded": True},
        {"payer_name": "Someone"},  # no e-mail: counts once
    ]
    assert mod.count_supporters(iter(supports)) == 2


def test_render_texts():
    assert "Be the first" in mod.render(0)
    assert "**1** person has" in mod.render(1)
    assert "**5** people have" in mod.render(5)
    assert mod.PAGE_URL in mod.render(5)


def test_update_readme_replaces_only_marked_block():
    updated = mod.update_readme(README, 3)
    assert "old" not in updated
    assert "**3** people" in updated
    assert updated.startswith("# Title") and updated.endswith("rest\n")


def test_update_readme_requires_markers():
    with pytest.raises(ValueError):
        mod.update_readme("# no markers\n", 1)
