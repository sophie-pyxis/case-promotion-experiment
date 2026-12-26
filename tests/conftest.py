"""Keep every test on this computer.

What it does: replaces the network connection with a refusal before any test runs.
Who calls it: pytest, automatically.
What it returns: nothing; a test that tries to reach a server fails with a clear message.

    test -> socket.connect -> refused     (the project needs no server, cloud or account)
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# All network libraries of Python end in this module.
import socket

# NoReturn tells the type checker that the function always raises.
from typing import NoReturn

# Fixtures are the hooks of pytest.
import pytest


# A named function gives a readable error.
def _refuse(*_: object) -> NoReturn:
    """Stop any connection."""
    # The words appear in the test report.
    raise RuntimeError("tests must not use the network")


# autouse applies the rule to every test, also to future ones.
@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Refuse every connection during a test."""
    # connect is the call that leaves the computer.
    monkeypatch.setattr(socket.socket, "connect", _refuse)
    # connect_ex is the variant that returns a code instead of raising.
    monkeypatch.setattr(socket.socket, "connect_ex", _refuse)
