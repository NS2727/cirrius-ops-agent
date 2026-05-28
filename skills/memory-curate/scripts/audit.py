"""Memory Bank audit: mis-home detection, decay rules, theme clustering."""
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import NamedTuple


STOP_WORDS = frozenset(
    "a an the is was in on to for of and or but with from that this it i my we "
    "are be been has have had do does did not no will can could would should may "
    "so if at by as all also about up out its they them their there then than".split()
)

DATE_RE = re.compile(r"\[(\d{4}-\d{2}-\d{2})\]")
PERSON_LIKE_RE = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b")


class MishomeCandidate(NamedTuple):
    section: str
    entry: str
    reason: str
    suggested_dest: str


class DecayCandidate(NamedTuple):
    section: str
    entry: str
    reason: str
    entry_date: date | None


class ThemeCluster(NamedTuple):
    theme_keywords: list[str]
    entries: list[tuple[str, str]]
    suggested_summary: str


def parse_memory_bank(path: Path) -> dict[str, list[str]]:
    """Parse MB file into dict mapping section name to list of entry strings."""
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")

    # Skip frontmatter
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break

    sections: dict[str, list[str]] = {}
    current_section: str | None = None

    for line in lines[start:]:
        stripped = line.strip()
        if stripped.startswith("### "):
            current_section = stripped[4:].strip()
            sections[current_section] = []
        elif stripped.startswith("## "):
            # Parent heading — not a leaf section
            current_section = None
        elif current_section is not None and stripped and not stripped.startswith("<!--"):
            sections[current_section].append(stripped)

    return sections


def detect_mishomed(
    sections: dict[str, list[str]],
    people_index: list[str],
    project_slugs: list[str],
) -> list[MishomeCandidate]:
    """Scan for entries that belong in COPs or people notes instead of MB."""
    candidates: list[MishomeCandidate] = []

    for section_name, entries in sections.items():
        for entry in entries:
            entry_lower = entry.lower()

            slug_match = next((s for s in project_slugs if s.lower() in entry_lower), None)
            if slug_match:
                candidates.append(MishomeCandidate(
                    section=section_name,
                    entry=entry,
                    reason="project-specific",
                    suggested_dest="relevant COP Resources",
                ))
                continue

            person_match = next((p for p in people_index if p.lower() in entry_lower), None)
            if person_match:
                candidates.append(MishomeCandidate(
                    section=section_name,
                    entry=entry,
                    reason="person-specific",
                    suggested_dest=f"40_Resources/People/{person_match}.md",
                ))
                continue

            # Fallback heuristic: no index to match against, flag for user review
            if not people_index:
                matches = PERSON_LIKE_RE.findall(entry)
                if matches:
                    candidates.append(MishomeCandidate(
                        section=section_name,
                        entry=entry,
                        reason="ambiguous",
                        suggested_dest="needs user review",
                    ))

    return candidates


def _parse_entry_date(entry: str) -> date | None:
    """Extract a [YYYY-MM-DD] date from an entry string."""
    m = DATE_RE.search(entry)
    if m:
        try:
            return datetime.strptime(m.group(1), "%Y-%m-%d").date()
        except ValueError:
            return None
    return None


def apply_decay_rules(
    sections: dict[str, list[str]],
    thresholds: dict[str, int],
    today: date | None = None,
) -> list[DecayCandidate]:
    """Apply per-section decay rules and return candidates for archival."""
    if today is None:
        today = date.today()

    candidates: list[DecayCandidate] = []
    pending_months = thresholds.get("pending_months", 2)
    implemented_months = thresholds.get("implemented_months", 4)

    improvements = sections.get("Implemented Improvements", [])
    improvements_lower = [e.lower() for e in improvements]

    # Friction Points Observed — resolved by improvement
    for entry in sections.get("Friction Points Observed", []):
        entry_no_date = DATE_RE.sub("", entry).strip().lower()
        words = set(entry_no_date.split()) - STOP_WORDS
        if words and any(
            len(words & (set(imp.split()) - STOP_WORDS)) >= max(2, len(words) // 2)
            for imp in improvements_lower
        ):
            candidates.append(DecayCandidate(
                section="Friction Points Observed",
                entry=entry,
                reason="resolved-by-improvement",
                entry_date=_parse_entry_date(entry),
            ))

    # Feature Gap Ideas — resolved-at marker
    for entry in sections.get("Feature Gap Ideas", []):
        if "resolved_at:" in entry.lower():
            candidates.append(DecayCandidate(
                section="Feature Gap Ideas",
                entry=entry,
                reason="resolved-at-marker",
                entry_date=_parse_entry_date(entry),
            ))

    # Pending Recommendations — stale
    for entry in sections.get("Pending Recommendations", []):
        entry_date = _parse_entry_date(entry)
        if entry_date is not None and (today - entry_date).days > pending_months * 30:
            candidates.append(DecayCandidate(
                section="Pending Recommendations",
                entry=entry,
                reason="pending-stale",
                entry_date=entry_date,
            ))

    # Implemented Improvements — aged
    for entry in sections.get("Implemented Improvements", []):
        entry_date = _parse_entry_date(entry)
        if entry_date is not None and (today - entry_date).days > implemented_months * 30:
            candidates.append(DecayCandidate(
                section="Implemented Improvements",
                entry=entry,
                reason="implemented-aged",
                entry_date=entry_date,
            ))

    # User Preferences / Workflow Patterns — superseded
    for section_name in ("User Preferences", "Workflow Patterns"):
        for entry in sections.get(section_name, []):
            entry_lower = entry.lower()
            if any(kw in entry_lower for kw in ("supersedes", "replaces", "updated:")):
                candidates.append(DecayCandidate(
                    section=section_name,
                    entry=entry,
                    reason="superseded",
                    entry_date=_parse_entry_date(entry),
                ))

    return candidates


def _tokenize(text: str) -> set[str]:
    """Lowercase, strip punctuation, remove stop words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return set(words) - STOP_WORDS


def detect_theme_clusters(
    sections: dict[str, list[str]],
    min_cluster_size: int = 5,
    similarity_threshold: float = 0.25,
    today: date | None = None,
) -> list[ThemeCluster]:
    """Detect clusters of similar entries using single-linkage Jaccard."""
    all_entries: list[tuple[str, str]] = []
    for section_name, entries in sections.items():
        for entry in entries:
            all_entries.append((section_name, entry))

    if len(all_entries) < min_cluster_size:
        return []

    token_sets = [_tokenize(entry) for _, entry in all_entries]

    # Build adjacency via Jaccard similarity
    n = len(all_entries)
    adj: dict[int, set[int]] = defaultdict(set)
    for i in range(n):
        if not token_sets[i]:
            continue
        for j in range(i + 1, n):
            if not token_sets[j]:
                continue
            intersection = len(token_sets[i] & token_sets[j])
            union = len(token_sets[i] | token_sets[j])
            if union > 0 and intersection / union >= similarity_threshold:
                adj[i].add(j)
                adj[j].add(i)

    # Single-linkage clustering via DFS
    visited: set[int] = set()
    clusters: list[list[int]] = []
    for i in range(n):
        if i in visited or i not in adj:
            continue
        cluster = []
        stack = [i]
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            cluster.append(node)
            stack.extend(adj.get(node, set()) - visited)
        if len(cluster) >= min_cluster_size:
            clusters.append(cluster)

    results: list[ThemeCluster] = []
    for cluster_indices in clusters:
        cluster_entries = [all_entries[i] for i in cluster_indices]
        # Top keywords
        word_counts: Counter[str] = Counter()
        for idx in cluster_indices:
            word_counts.update(token_sets[idx])
        top_keywords = [w for w, _ in sorted(word_counts.most_common(), key=lambda x: (-x[1], x[0]))[:3]]

        # Date range
        dates = []
        for _, entry in cluster_entries:
            d = _parse_entry_date(entry)
            if d:
                dates.append(d)
        if dates:
            date_range = f"{min(dates).isoformat()} – {max(dates).isoformat()}"
        else:
            date_range = "undated"

        # Longest entry for summary seed
        longest = max(cluster_entries, key=lambda e: len(e[1]))[1]
        summary_seed = longest[:100] + "..." if len(longest) > 100 else longest

        today_str = (today or date.today()).strftime("%Y-%m")
        suggested = (
            f"[{today_str} rollup] Theme: {', '.join(top_keywords)}. "
            f"Replaces {len(cluster_entries)} entries ({date_range}). "
            f"Synthesized observation: {summary_seed}"
        )

        results.append(ThemeCluster(
            theme_keywords=top_keywords,
            entries=cluster_entries,
            suggested_summary=suggested,
        ))

    return results


def format_archive_block(
    entries: list[tuple[str, str, str]],
    run_date: date,
    reason: str,
) -> str:
    """Format entries for the archive file.

    Each entry is (section, entry_text, action_reason).
    """
    lines = [f"## Archived {run_date.isoformat()} — {reason}\n"]
    for section, entry_text, _ in entries:
        lines.append(f"- **[{section}]** {entry_text}")
    return "\n".join(lines) + "\n"


def main() -> None:
    p = argparse.ArgumentParser(description="Memory Bank audit helper")
    p.add_argument("--mb-path", required=True, type=Path)
    p.add_argument("--people-index", default="[]")
    p.add_argument("--project-slugs", default="[]")
    p.add_argument("--decay-pending-months", type=int, default=2)
    p.add_argument("--decay-implemented-months", type=int, default=4)
    p.add_argument("--min-cluster-size", type=int, default=5)
    p.add_argument("--mode", choices=["mishome", "decay", "cluster", "all"], default="all")
    args = p.parse_args()

    try:
        people = json.loads(args.people_index)
        slugs = json.loads(args.project_slugs)
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON argument: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        sections = parse_memory_bank(args.mb_path)
    except FileNotFoundError:
        print(f"ERROR: Memory Bank not found: {args.mb_path}", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"ERROR: Cannot read Memory Bank (permission denied): {args.mb_path}", file=sys.stderr)
        sys.exit(1)
    except UnicodeDecodeError as e:
        print(f"ERROR: Memory Bank encoding error (expected UTF-8): {e}", file=sys.stderr)
        sys.exit(1)
    thresholds = {
        "pending_months": args.decay_pending_months,
        "implemented_months": args.decay_implemented_months,
    }

    result: dict[str, list] = {}

    if args.mode in ("mishome", "all"):
        mishomed = detect_mishomed(sections, people, slugs)
        result["mishomed"] = [m._asdict() for m in mishomed]

    if args.mode in ("decay", "all"):
        decay = apply_decay_rules(sections, thresholds)
        result["decay"] = [
            {**d._asdict(), "entry_date": d.entry_date.isoformat() if d.entry_date else None}
            for d in decay
        ]

    if args.mode in ("cluster", "all"):
        clusters = detect_theme_clusters(sections, min_cluster_size=args.min_cluster_size)
        result["clusters"] = [
            {
                "theme_keywords": c.theme_keywords,
                "entries": c.entries,
                "suggested_summary": c.suggested_summary,
            }
            for c in clusters
        ]

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
