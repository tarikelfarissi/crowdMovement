"""The physics stays importable without pygame, so it can run headless."""

import subprocess
import sys


def test_simulation_does_not_import_pygame() -> None:
    code = "import sys, crowdmovement.simulation; print('pygame' in sys.modules)"
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert result.stdout == "False\n"
