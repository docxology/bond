"""bond_manuscript — the PROJECT BOND compendium generator (public API)."""

from __future__ import annotations

__version__ = "1.0.0"

from .compendium import (
    ImportedChapter,
    PackageInfo,
    Reference,
    ReferenceConflict,
    build_architecture_section,
    build_package_section,
    build_references_bib,
    build_references_section,
    discover_packages,
    import_package_abstract,
    import_package_sections,
    merge_references,
    parse_references,
)

__all__ = [
    "ImportedChapter",
    "PackageInfo",
    "Reference",
    "ReferenceConflict",
    "build_architecture_section",
    "build_package_section",
    "build_references_bib",
    "build_references_section",
    "discover_packages",
    "import_package_abstract",
    "import_package_sections",
    "merge_references",
    "parse_references",
]
