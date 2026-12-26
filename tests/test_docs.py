"""Prove that the documents say what the code does, in both languages.

What it does: draws again, compares with the committed files, and follows every local link.
Who calls it: pytest, on every push.
What it returns: nothing; a failed assertion means that `python tasks.py docs` was forgotten.

    docs/results.json -> build_docs -> figures, pages, README tables == committed files?
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The results are plain JSON.
import json

# Patterns find links and loaded files.
import re

# sys.path needs the tools folder, which is not an installed package.
import sys

# Paths work the same on all systems.
from pathlib import Path

# pytest runs a test once per language.
import pytest

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]
# The tools are scripts, so their folder is added by hand.
sys.path.insert(0, str(ROOT / "tools"))

# The builder of figures and pages.
import build_docs

# The language of the build.
import words

# All documents for people, in both languages.
DOCUMENTS = [ROOT / "README.md", ROOT / "README.pt-BR.md", *(ROOT / "docs").rglob("*.md")]


# A figure from last month may show a rule that no longer exists.
@pytest.mark.parametrize("code", words.LANGUAGES)
def test_figures_and_pages_are_up_to_date(code: str) -> None:
    """Drawing again gives the committed files, and every text has a translation."""
    # The committed files, read before the build writes the figures again.
    folder = ROOT / "docs"
    # Figures and pages of both languages.
    before = {file: file.read_text(encoding="utf-8") for file in [*folder.rglob("*.svg"), *folder.rglob("*.html")]}
    # Everything inside the block uses this language.
    with words.language(code):
        # Every figure and the page, compared as text.
        for file, text in build_docs.build().items():
            # The name helps to find the stale one.
            assert before[file] == text, file.name
    # A half-translated page would confuse more than an English one.
    assert words.missing == []


# The README is read more often than the results file.
@pytest.mark.parametrize(("code", "name"), [("en-GB", "README.md"), ("pt-BR", "README.pt-BR.md")])
def test_the_readme_shows_the_measured_numbers(code: str, name: str) -> None:
    """Both tables of both READMEs come from docs/results.json."""
    # The document as a reader sees it.
    text = (ROOT / name).read_text(encoding="utf-8")
    # The tables are built in the language of the document.
    with words.language(code):
        # The story of one experiment.
        assert build_docs.markdown(build_docs.RESULT_HEADER, build_docs.result_rows()) in text
        # The proof of the method.
        assert build_docs.markdown(build_docs.CHECK_HEADER, build_docs.check_rows()) in text


# Numbers in sentences go stale more easily than numbers in tables.
def test_numbers_in_sentences_come_from_the_results() -> None:
    """The numbers that the documents repeat are the stored ones."""
    # The stored results.
    data = json.loads((ROOT / "docs" / "results.json").read_text(encoding="utf-8"))
    # Shortcuts for the longest paths.
    plan, checks = data["plan"], data["validation"]
    # Document and the numbers that it must contain.
    expected = {
        # Size with and without the past, and the damage of a late covariate.
        "adr/0007-past-margin-as-covariate.md": [
            # Advertisers per arm in the plan.
            f"{plan['per_arm']:,}",
            # The same without the past.
            f"{plan['per_arm_without_past']:,}",
            # The saving in percent.
            f"{1 - plan['per_arm'] / plan['per_arm_without_past']:.0%}",
            # The biased estimate.
            build_docs.money(checks["intervals"]["mean late"]),
        ],
        # Error and price of twenty looks, and the first limit.
        "adr/0005-planned-looks.md": [
            # Error with the usual limit.
            build_docs.percent(data["looks"][19][1]),
            # Extra advertisers with the planned limits.
            build_docs.percent(data["looks"][19][2] - 1),
            # The caution of the other method.
            build_docs.percent(checks["looking"]["always valid"][0]),
            # The strictest limit.
            f"{plan['critical'][0]:.2f}",
        ],
        # Coverage and size.
        "architecture.md": [build_docs.percent(checks["intervals"]["coverage adjusted"][0]), f"{plan['total']:,}"],
        # The wrong unit.
        "mentoring.md": [build_docs.percent(checks["unit"]["weekly rows"][0])],
    }
    # Go through the documents.
    for name, numbers in expected.items():
        # The English document and its Portuguese version.
        english, portuguese = (ROOT / "docs" / folder / name for folder in ("", "pt-BR"))
        # Every number must be there, in the form of each language.
        for number in numbers:
            # As written in English.
            assert number in english.read_text(encoding="utf-8"), (name, number)
            # Commas and points change places in Portuguese.
            swapped = number.translate(str.maketrans(",.", ".,"))
            # As written in Portuguese.
            assert swapped in portuguese.read_text(encoding="utf-8"), (name, swapped)


# A page that needs a server elsewhere stops working when that server does.
def test_the_pages_load_nothing_from_outside() -> None:
    """Links may leave the page; scripts, styles, pictures and fonts may not."""
    # Pages and figures of both languages.
    files = [*(ROOT / "docs").rglob("*.html"), *(ROOT / "docs").rglob("*.svg")]
    # Ways in which a browser loads something.
    loading = re.compile(r"""(?:\ssrc=["']|<link[^>]*href=["']|url\(|@import\s+["'])https?:""")
    # An empty list means that everything is inside.
    assert not [file.name for file in files if loading.search(file.read_text(encoding="utf-8"))]


# A broken link in a study guide ends the study.
def test_links_between_documents_work() -> None:
    """Every relative link leads to a file."""
    # Documents in both languages.
    for document in DOCUMENTS:
        # The part in round brackets, without an anchor.
        for target in re.findall(r"\]\(([^)#]+)[^)]*\)", document.read_text(encoding="utf-8")):
            # Addresses on the web are not checked here, because tests run without a network.
            if not target.startswith("http"):
                # The link starts at the folder of the document.
                assert (document.parent / target).exists(), f"{document.name}: {target}"


# A reader in one language must not miss a document.
def test_every_document_exists_in_both_languages() -> None:
    """Each English document has a Portuguese twin, and both start with the switch."""
    # The English documents under docs/.
    folder = ROOT / "docs"
    # Portuguese files are the twins, not the originals.
    english = [file.relative_to(folder) for file in folder.rglob("*.md") if "pt-BR" not in file.parts]
    # At least the eight decisions and three guides.
    assert len(english) >= 11
    # The twin has the same name.
    for name in english:
        # A missing file fails here with its name.
        assert (folder / "pt-BR" / name).is_file(), name
    # The first line leads to the other language.
    for document in DOCUMENTS:
        # Both names are visible in both versions.
        first = document.read_text(encoding="utf-8").splitlines()[0]
        # One of them is the link.
        assert "English" in first and "Português" in first, document


# Sources carry the arguments, so their quality is a rule and not a taste.
def test_no_wiki_is_used_as_a_source() -> None:
    """Papers, theses, standards, books and official documents only."""
    # Every link in every document.
    for document in DOCUMENTS:
        # The word would appear in the address.
        assert not re.search(r"https?://[^\s)]*wiki", document.read_text(encoding="utf-8")), document.name
