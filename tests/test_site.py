import json
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
SITE_SOURCES = ROOT / "website"
SCHEMA_PATH = ROOT / "schema" / "playbook.schema.json"
SCHEMA_URL = "https://thurbeen.github.io/agent-playbooks/schema/playbook.schema.json"
MARKDOWN_LINK_TARGET = re.compile(r"\]\((?P<target>[^)\s]+)\)")
PAGES_RENDERED_FROM_THE_REPOSITORY = {
    "index.md": ROOT / "README.md",
    "SPEC.md": ROOT / "SPEC.md",
    "schema/playbook.schema.json": SCHEMA_PATH,
}


def build_site(config: Path, out: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["mkdocs", "build", "--strict", "--config-file", str(config), "--site-dir", str(out)],
        capture_output=True,
        text=True,
    )


def test_schema_id_is_its_pages_url():
    assert json.loads(SCHEMA_PATH.read_text())["$id"] == SCHEMA_URL


def test_spec_and_readme_link_the_schema_by_its_pages_url():
    for document in (ROOT / "SPEC.md", ROOT / "README.md"):
        schema_links = [
            match["target"]
            for match in MARKDOWN_LINK_TARGET.finditer(document.read_text())
            if "playbook.schema.json" in match["target"]
        ]
        assert schema_links, document.name
        assert set(schema_links) == {SCHEMA_URL}, document.name


def test_site_pages_are_the_repository_files_themselves():
    for page, source in PAGES_RENDERED_FROM_THE_REPOSITORY.items():
        assert (SITE_SOURCES / page).is_symlink(), page
        assert (SITE_SOURCES / page).resolve() == source.resolve(), page


def test_site_holds_no_second_copy_of_the_spec():
    spec_headings = {line for line in (ROOT / "SPEC.md").read_text().splitlines() if line.startswith("## ")}
    own_files = [path for path in SITE_SOURCES.rglob("*") if path.is_file() and not path.is_symlink()]
    copies = {path.name for path in own_files if spec_headings & set(path.read_text().splitlines())}
    assert copies == set()


def test_strict_build_serves_the_spec_and_the_schema(tmp_path: Path):
    result = build_site(ROOT / "mkdocs.yml", tmp_path)
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "schema" / "playbook.schema.json").read_bytes() == SCHEMA_PATH.read_bytes()
    assert "Playbooks and skills" in (tmp_path / "SPEC" / "index.html").read_text()


def build_single_page(tmp_path: Path, page: str) -> subprocess.CompletedProcess[str]:
    pages = tmp_path / "pages"
    pages.mkdir()
    (pages / "index.md").write_text(page)
    config = yaml.safe_load((ROOT / "mkdocs.yml").read_text())
    config["docs_dir"] = str(pages)
    del config["nav"]
    (tmp_path / "mkdocs.yml").write_text(yaml.safe_dump(config))
    return build_site(tmp_path / "mkdocs.yml", tmp_path / "out")


def test_strict_build_passes_a_page_whose_anchors_resolve(tmp_path: Path):
    result = build_single_page(tmp_path, "# Home\n\n## Rules\n\nSee [the rules](#rules).\n")
    assert result.returncode == 0, result.stderr


def test_strict_build_fails_on_a_broken_anchor(tmp_path: Path):
    result = build_single_page(tmp_path, "# Home\n\n## Rules\n\nSee [the rules](#no-such-section).\n")
    assert result.returncode != 0
    assert any(
        line.startswith("WARNING") and "#no-such-section" in line for line in result.stderr.splitlines()
    ), result.stderr
