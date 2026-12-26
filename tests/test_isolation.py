"""Prove that the project cannot reach a server or a cloud account.

What it does: tries a connection, and looks for cloud packages in the lock file.
Who calls it: pytest.
What it returns: nothing; a failed assertion stops the CI.

    connection -> refused     requirements.lock -> no cloud SDK
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# A direct attempt is the best proof.
import socket

# Paths work the same on all systems.
from pathlib import Path

# pytest checks the expected error.
import pytest

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]


# If this test fails, every other test could reach the network.
def test_a_connection_is_refused() -> None:
    """The rule in conftest.py is active."""
    # The message comes from our own refusal, not from the system.
    with socket.socket() as link, pytest.raises(RuntimeError, match="must not use the network"):
        # Port 9 on this computer; the call never gets that far.
        link.connect(("127.0.0.1", 9))


# Without an SDK there is nothing that could read credentials.
def test_no_cloud_package_is_installed() -> None:
    """The lock file holds no client of a cloud provider."""
    # Every package that the project may install.
    lock = (ROOT / "requirements.lock").read_text(encoding="utf-8")
    # The usual names of cloud clients.
    for name in ("boto", "azure", "google-cloud", "databricks", "snowflake"):
        # Name the package in the failure.
        assert name not in lock, name
