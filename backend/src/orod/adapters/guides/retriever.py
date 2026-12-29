from __future__ import annotations

from collections.abc import Collection, Sequence

from orod.adapters.guides.ranking import (
    by_library,
    describe_finding,
    describe_guide,
    guides_for,
    usable_guides,
)
from orod.domain.errors import ModelError, PatchRejectedError
from orod.domain.guides import FixGuide, GuideSearch
from orod.domain.models import Finding
from orod.ports.guides import GuideChooser

# Room for every guide of the largest weakness; a test compares it with the library.
MAX_CANDIDATES = 20


class FixGuideRetriever:
    """Finds the guides written for a finding's rule and lets a model pick the fitting one.

    A rule fires in very different situations, and ``evals/retrieval`` shows that neither
    embeddings nor keywords tell them apart well, while a chat model does. Without a model the
    order comes from the libraries the file imports.
    """

    def __init__(self, guides: Sequence[FixGuide]) -> None:
        self._guides = list(guides)

    async def find(
        self,
        finding: Finding,
        source: str,
        limit: int,
        chooser: GuideChooser | None = None,
        available: Collection[str] | None = None,
    ) -> GuideSearch:
        guides = guides_for(finding, self._guides)
        if available is not None:
            guides = usable_guides(guides, available)
        candidates = by_library(guides, source)[:MAX_CANDIDATES]
        if chooser is None or not candidates:
            return GuideSearch(guides=candidates[:limit])
        options = {guide.id: describe_guide(guide) for guide in candidates}
        try:
            choice = await chooser.choose_guide(describe_finding(finding, source), options)
        except (ModelError, PatchRejectedError) as exc:
            return GuideSearch(guides=candidates[:limit], degraded=str(exc)[:200])
        return GuideSearch(guides=[guide for guide in candidates if guide.id == choice])
