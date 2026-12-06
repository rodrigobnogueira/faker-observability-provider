"""The README is executable documentation, and this test keeps it honest.

Every ```python block in the README is executed on its own, exactly as a reader would
paste it, so each block has to carry its own imports. Every method the "Available
Methods" tables name has to exist on the provider.
"""

import re
from pathlib import Path
from typing import Any

import pytest
from faker import Faker

from faker_observability import ObservabilityProvider


README_PATH = Path(__file__).resolve().parent.parent / "README.md"
README_TEXT = README_PATH.read_text(encoding="utf-8")

PYTHON_BLOCK_RE = re.compile(r"^```python\n(.*?)^```", re.MULTILINE | re.DOTALL)
TABLE_ROW_RE = re.compile(r"^\|.*$", re.MULTILINE)
METHOD_NAME_RE = re.compile(r"`([a-z_0-9]+)\(")

PYTHON_BLOCKS = PYTHON_BLOCK_RE.findall(README_TEXT)
BLOCK_IDS = [f"block{index}" for index, _ in enumerate(PYTHON_BLOCKS, start=1)]


def test_readme_has_python_examples() -> None:
    """Guard the regex itself: a README whose examples stopped matching proves nothing."""
    assert len(PYTHON_BLOCKS) >= 2, "no fenced python examples found in README.md"


@pytest.mark.parametrize("source", PYTHON_BLOCKS, ids=BLOCK_IDS)
def test_readme_example_runs(source: str) -> None:
    """Every documented snippet must run as written, in a fresh namespace."""
    namespace: dict[str, Any] = {}
    exec(compile(source, str(README_PATH), "exec"), namespace)  # noqa: S102 - the README is our own file


def test_readme_documents_only_real_methods() -> None:
    documented = sorted({name for row in TABLE_ROW_RE.findall(README_TEXT) for name in METHOD_NAME_RE.findall(row)})
    assert documented, "no methods found in the README's tables"

    fake = Faker()
    fake.add_provider(ObservabilityProvider)
    missing = [name for name in documented if not callable(getattr(fake, name, None))]
    assert not missing, f"README documents methods that do not exist: {missing}"
