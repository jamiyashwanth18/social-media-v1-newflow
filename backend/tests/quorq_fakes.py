"""Fakes for the outside services this app calls (written by Quorq; do not edit).

Every hosted service (an LLM, payments, email...) is called from one file under
app/integrations/, its seam. In every test, each public function of every seam is
replaced by a fake, so no test ever reaches a real service: the checks have no key for
it and no network.

A test sets what the service replies:

    def test_reads_the_report(auth_client, fake_outside):
        fake_outside.reply("anthropic.interpret_imaging", {"sacroiliitis": True})
        ...
        assert fake_outside.calls("anthropic.interpret_imaging")

The reply may be a function, called with the same arguments as the seam function, and an
exception, which the fake raises (to test what the app does when the service fails). A
call with no reply set raises OutsideServiceNotFaked, which names what to set.

Tests have no internet: a connection to any address that is not this machine or a
private network (the database, a container beside it) raises OutsideNetworkBlocked. So a
service called outside its seam, or with no seam at all, fails at once instead of
waiting for a timeout.

Both failures fail the test even when the app catches them (an `except Exception`
fallback): the test ends with an error that names the call. A test of how the app
handles a failing service sets an exception as the reply instead.

App code must call a seam through its module (`from app.integrations import anthropic`,
then `anthropic.interpret_imaging(...)`), never `from app.integrations.anthropic import
interpret_imaging`: the fake replaces the module's function, not a name bound elsewhere.

A unit test of a seam's own code is marked @pytest.mark.real_seams: its seams stay real.
"""

from __future__ import annotations

import copy
import importlib
import inspect
import ipaddress
import pkgutil
import socket
from collections.abc import Callable, Iterator
from typing import Any

import pytest


class OutsideServiceNotFaked(RuntimeError):
    """A seam function was called in a test that set no reply for it."""


class OutsideNetworkBlocked(ConnectionError):
    """A test tried to reach a host on the internet."""


class FakeOutside:
    def __init__(self) -> None:
        self._replies: dict[str, Any] = {}
        self._calls: dict[str, list[tuple[tuple[Any, ...], dict[str, Any]]]] = {}
        self.functions: list[str] = []
        self.problems: list[str] = []

    def reply(self, name: str, value: Any) -> None:
        """What "<seam>.<function>" returns (or raises, for an exception) from now on."""
        if self.functions and name not in self.functions:
            known = ", ".join(self.functions)
            raise KeyError(f"{name} is not a seam function. The seam functions are: {known}")
        self._replies[name] = value

    def calls(self, name: str) -> list[tuple[tuple[Any, ...], dict[str, Any]]]:
        """The (args, kwargs) of each call to "<seam>.<function>", in order."""
        return list(self._calls.get(name, []))

    def fake(self, name: str) -> Callable[..., Any]:
        def call(*args: Any, **kwargs: Any) -> Any:
            self._calls.setdefault(name, []).append((args, kwargs))
            if name not in self._replies:
                problem = (
                    f"{name} is an outside service and this test set no reply for it. "
                    f'Call fake_outside.reply("{name}", <what it returns>) first.'
                )
                self.problems.append(problem)
                raise OutsideServiceNotFaked(problem)
            value = self._replies[name]
            if isinstance(value, BaseException):
                raise value
            if callable(value):
                return value(*args, **kwargs)
            return copy.deepcopy(value)

        call.__name__ = name.rsplit(".", 1)[-1]
        return call


def _seam_modules() -> list[Any]:
    try:
        package = importlib.import_module("app.integrations")
    except ModuleNotFoundError:
        return []
    return [
        importlib.import_module(f"app.integrations.{info.name}")
        for info in pkgutil.iter_modules(package.__path__)
        if not info.name.startswith("_")
    ]


_real_getaddrinfo = socket.getaddrinfo


def _local(host: str) -> bool:
    """True for this machine and private networks: an address, or a name all of whose
    addresses are local. A name that does not resolve is left to fail on its own."""
    try:
        addresses = [ipaddress.ip_address(host.split("%", 1)[0])]
    except ValueError:
        try:
            infos = _real_getaddrinfo(host, None)
        except OSError:
            return True
        addresses = [ipaddress.ip_address(str(info[4][0]).split("%", 1)[0]) for info in infos]
    return all(a.is_loopback or a.is_private or a.is_link_local for a in addresses)


def _block_internet(fakes: FakeOutside, monkeypatch: pytest.MonkeyPatch) -> None:
    def guard(connect: Callable[..., Any]) -> Callable[..., Any]:
        def guarded(sock: socket.socket, address: Any) -> Any:
            if sock.family in (socket.AF_INET, socket.AF_INET6) and not _local(str(address[0])):
                problem = (
                    f"This test tried to reach {address[0]}:{address[1]} on the internet. "
                    "Tests never call an outside service: call it from its seam under "
                    "app/integrations/ and set the reply with fake_outside.reply(...)."
                )
                fakes.problems.append(problem)
                raise OutsideNetworkBlocked(problem)
            return connect(sock, address)

        return guarded

    monkeypatch.setattr(socket.socket, "connect", guard(socket.socket.connect))
    monkeypatch.setattr(socket.socket, "connect_ex", guard(socket.socket.connect_ex))


@pytest.fixture(autouse=True)
def fake_outside(
    request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch
) -> Iterator[FakeOutside]:
    fakes = FakeOutside()
    _block_internet(fakes, monkeypatch)
    if request.node.get_closest_marker("real_seams") is None:
        for module in _seam_modules():
            key = module.__name__.rsplit(".", 1)[-1]
            for attr, value in inspect.getmembers(module, inspect.isfunction):
                if attr.startswith("_") or value.__module__ != module.__name__:
                    continue
                name = f"{key}.{attr}"
                fakes.functions.append(name)
                monkeypatch.setattr(module, attr, fakes.fake(name))
    yield fakes
    if fakes.problems:
        pytest.fail("\n".join(dict.fromkeys(fakes.problems)), pytrace=False)


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "real_seams: keep the outside-service seams real")
