from __future__ import annotations

from typing import Protocol

from orod.domain.guides import GuideSearch
from orod.domain.models import Finding


class GuideChooser(Protocol):
    async def choose_guide(self, finding: str, options: dict[str, str]) -> str | None:
        """The id of the option written for this situation, or None when none fits."""
        ...


class GuideRetriever(Protocol):
    async def find(
        self, finding: Finding, source: str, limit: int, chooser: GuideChooser | None = None
    ) -> GuideSearch:
        """Guides for ``finding``, given the content of the flagged file."""
        ...
