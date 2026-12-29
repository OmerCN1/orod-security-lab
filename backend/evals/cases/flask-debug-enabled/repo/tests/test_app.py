"""Flask is not installed in the fixture environment, so a small stand-in replaces it."""

import sys
from collections.abc import Callable
from types import ModuleType


class Flask:
    def __init__(self, name: str) -> None:
        self.routes: dict[str, Callable[[], str]] = {}
        self.runs = 0

    def route(self, path: str) -> Callable[[Callable[[], str]], Callable[[], str]]:
        def register(view: Callable[[], str]) -> Callable[[], str]:
            self.routes[path] = view
            return view

        return register

    def run(self, *args: object, **options: object) -> None:
        self.runs += 1


stand_in = ModuleType("flask")
stand_in.Flask = Flask
sys.modules["flask"] = stand_in

from app import app, serve  # noqa: E402


def test_the_health_route_answers_ok() -> None:
    assert app.routes["/health"]() == "ok"


def test_serve_still_starts_the_application() -> None:
    before = app.runs
    serve()
    assert app.runs == before + 1
