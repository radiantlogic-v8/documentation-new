#!/usr/bin/env python3
"""Validate a RadiantOne release notes change set against the dev input file.

Structure checks: frontmatter, H1 heading, jump links, index entry, release dates.
Completeness checks: ticket IDs, CVEs and CVE severities match the dev input file.

Stdlib only. Run from the PR checkout, using the config and this script from main:

  python3 validate_release_notes.py \
    --repo . \
    --config .automation-main/docs-automation/release-notes-config.json \
    --base-branch v9 \
    --input docs-automation/inputs/v9.1.2.md

Exit codes: 0 = no FAIL results (WARN allowed), 1 = validation failed, 2 = usage or config error.
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
CVE_RE = re.compile(r"\bCVE-\d{4}-\d{4,}\b")
SEVERITY_RE = re.compile(r"\b(CRITICAL|HIGH|MEDIUM|LOW)\b")
VERSION_TOKEN_RE = re.compile(r"\bv\d+(?:\.\d+)+\b")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
ANCHOR_LINK_RE = re.compile(r"\]\(#([^)\s]+)\)")
DATE_LINE_RE = re.compile(r"^([A-Za-z]+\.? \d{1,2}, \d{4})\s*$", re.M)
INDEX_DATE_RE = re.compile(r"Release Date:\s*([A-Za-z]+\.?\s+\d{1,2},?\s+\d{4})")
VULN_DATE_RE = re.compile(r"^Release date:\s*(.+?)\s*$", re.M)
INPUT_NAME_RE = re.compile(r"^v(\d+\.\d+\.\d+)\.md$")


class Results:
    def __init__(self):
        self.rows = []

    def add(self, level, check, detail):
        self.rows.append((level, check, detail))

    def emit(self, check, problems, ok_detail):
        """Emit one row per (level, message) problem, or a single PASS row when there are none."""
        if not problems:
            self.add("PASS", check, ok_detail)
            return
        for level, message in problems:
            self.add(level, check, message)

    def failed(self):
        return any(level == "FAIL" for level, _, _ in self.rows)

    def markdown(self):
        counts = {lv: sum(1 for r in self.rows if r[0] == lv) for lv in ("PASS", "WARN", "FAIL")}
        lines = ["| Result | Check | Detail |", "|---|---|---|"]
        for level, check, detail in self.rows:
            safe = detail.replace("|", "\\|").replace("\n", " ")
            lines.append("| %s | %s | %s |" % (level, check, safe))
        lines.append("")
        lines.append("Summary: %d PASS, %d WARN, %d FAIL" % (counts["PASS"], counts["WARN"], counts["FAIL"]))
        return "\n".join(lines)


DASH_VARIANTS = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2212"), "-")


def read_text(path):
    """Read a file and normalize dash look-alikes so CVE/ticket IDs match reliably."""
    with open(path, encoding="utf-8-sig") as handle:
        return handle.read().translate(DASH_VARIANTS)


def parse_date(text):
    value = text.strip().replace(".", "")
    value = re.sub(r"^Sept\b", "Sep", value)
    value = re.sub(r"\s*,\s*", ", ", value)
    value = re.sub(r"\s+", " ", value)
    for fmt in ("%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def split_frontmatter(text):
    match = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*\n", text, re.S)
    if not match:
        return {}, text
    fields = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip("\"'")
    return fields, text[match.end():]


def prose_lines(text):
    """Yield lines outside fenced code blocks."""
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield line


def slugify(heading):
    """GitHub-style anchor slug."""
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\- ]", "", slug)
    return slug.replace(" ", "-")


def heading_slugs(text):
    seen, slugs = {}, set()
    for line in prose_lines(text):
        match = HEADING_RE.match(line)
        if not match:
            continue
        base = slugify(match.group(2))
        count = seen.get(base, 0)
        slugs.add(base if count == 0 else "%s-%d" % (base, count))
        seen[base] = count + 1
    return slugs


def version_tokens_check(results, check, text, expected):
    tokens = set(VERSION_TOKEN_RE.findall(text))
    if tokens == {expected}:
        results.add("PASS", check, "mentions %s only" % expected)
    else:
        found = ", ".join(sorted(tokens)) or "no version"
        results.add("FAIL", check, "expected only %s, found %s" % (expected, found))


def vulnerability_section(text, expected):
    lines = list(prose_lines(text))
    start = end = None
    for index, line in enumerate(lines):
        match = HEADING_RE.match(line)
        if not match or len(match.group(1)) != 2:
            continue
        if start is None and match.group(2).strip() == expected:
            start = index
        elif start is not None:
            end = index
            break
    if start is None:
        return None
    stop = end if end is not None else len(lines)
    return "\n".join(lines[start + 1:stop])


BRACKET_RE = re.compile(r"\[([^\[\]]+)\]")


def extract_tickets(text, prefixes):
    """Extract ticket IDs, expanding shorthand numbers inside brackets like [IV4-958,985 SQ-2213]."""
    if not prefixes:
        return set()
    prefix_alt = "|".join(re.escape(p) for p in prefixes)
    full_re = re.compile(r"\b(%s)-(\d+)\b" % prefix_alt)
    token_re = re.compile(r"\b(?:(?P<prefix>%s)-(?P<num>\d+)|(?P<bare>\d+))\b" % prefix_alt)
    tickets = {"%s-%s" % (p, n) for p, n in full_re.findall(text)}
    for bracket in BRACKET_RE.findall(text):
        current_prefix = None
        for match in token_re.finditer(bracket):
            if match.group("prefix"):
                current_prefix = match.group("prefix")
                tickets.add("%s-%s" % (current_prefix, match.group("num")))
            elif current_prefix and match.group("bare"):
                tickets.add("%s-%s" % (current_prefix, match.group("bare")))
    return tickets


def vulnerability_rows(section):
    """Map CVE -> list of (severity_or_None, title_or_None), one entry per table row."""
    rows = {}
    for line in section.splitlines():
        cves = CVE_RE.findall(line)
        if not cves:
            continue
        severity = SEVERITY_RE.search(line)
        title = None
        stripped = line.strip()
        if stripped.startswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if len(cells) >= 3:
                title = cells[1]
        for cve in cves:
            rows.setdefault(cve, []).append((severity.group(1) if severity else None, title))
    return rows


def parse_input(text, prefixes):
    """Return (ticket IDs, CVE -> severity or None, list of conflict messages)."""
    tickets = extract_tickets(text, prefixes)
    found = {}
    context = None
    for line in text.splitlines():
        heading = HEADING_RE.match(line)
        if heading:
            words = set(SEVERITY_RE.findall(line))
            context = words.pop() if len(words) == 1 else None
            continue
        cves = CVE_RE.findall(line)
        if not cves:
            continue
        severities = set(SEVERITY_RE.findall(line)) or ({context} if context else set())
        for cve in cves:
            found.setdefault(cve, set()).update(severities)
    conflicts = []
    cve_severity = {}
    for cve, severities in found.items():
        if len(severities) > 1:
            conflicts.append("%s has conflicting severities in input: %s" % (cve, ", ".join(sorted(severities))))
            cve_severity[cve] = None
        else:
            cve_severity[cve] = next(iter(severities)) if severities else None
    return tickets, cve_severity, conflicts


def finish(results, report_path):
    report = results.markdown()
    print(report)
    if report_path:
        with open(report_path, "w", encoding="utf-8") as handle:
            handle.write(report + "\n")
    return 1 if results.failed() else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".", help="root of the release branch checkout")
    parser.add_argument("--config", required=True, help="path to release-notes-config.json (from main)")
    selector = parser.add_mutually_exclusive_group(required=True)
    selector.add_argument("--stream", help="stream key in the config, for example v9")
    selector.add_argument("--base-branch", help="PR base branch, matched against each stream's baseBranch")
    parser.add_argument("--input", required=True, help="dev input file, for example docs-automation/inputs/v9.1.2.md")
    parser.add_argument("--report", help="also write the markdown report to this file")
    args = parser.parse_args(argv)

    try:
        config = json.loads(read_text(args.config))
    except (OSError, ValueError) as error:
        print("Cannot read config: %s" % error, file=sys.stderr)
        return 2

    streams = config.get("streams", {})
    stream_key = None
    for key, stream in streams.items():
        if (args.stream and key == args.stream) or (args.base_branch and stream.get("baseBranch") == args.base_branch):
            stream_key = key
    if stream_key is None:
        print("No stream in config matches the given stream or base branch.", file=sys.stderr)
        return 2
    stream = streams[stream_key]

    ticket_prefixes = config.get("ticketPrefixes", [])
    results = Results()

    name_match = INPUT_NAME_RE.match(os.path.basename(args.input))
    if not name_match:
        results.add("FAIL", "input file name", "expected vX.Y.Z.md, got %s" % os.path.basename(args.input))
        return finish(results, args.report)
    version = name_match.group(1)
    if not version.startswith(stream["versionPrefix"]):
        results.add("FAIL", "stream", "version %s does not belong to stream %s" % (version, stream_key))
        return finish(results, args.report)

    expected = "v" + version
    major, minor, patch = version.split(".")
    file_name = stream["fileTemplate"].format(major=major, minor=minor, patch=patch)
    release_path = os.path.join(args.repo, stream["releaseNotesDir"], file_name)
    input_path = args.input if os.path.isabs(args.input) else os.path.join(args.repo, args.input)

    # Inputs and release file must exist before anything else can be checked.
    if not os.path.exists(input_path):
        results.add("FAIL", "dev input", "not found at %s; commit the dev list as docs-automation/inputs/%s.md" % (args.input, expected))
        return finish(results, args.report)
    if not os.path.exists(release_path):
        results.add("FAIL", "release notes file", "expected %s" % os.path.relpath(release_path, args.repo))
        return finish(results, args.report)

    input_text = read_text(input_path)
    input_tickets, input_severity, input_conflicts = parse_input(input_text, ticket_prefixes)
    input_cves = set(input_severity)

    release_text = read_text(release_path)
    frontmatter, body = split_frontmatter(release_text)

    # Structure: frontmatter and H1 must carry exactly the expected version.
    version_tokens_check(results, "frontmatter title", frontmatter.get("title", ""), expected)
    version_tokens_check(results, "frontmatter description", frontmatter.get("description", ""), expected)
    h1 = None
    for line in prose_lines(body):
        match = HEADING_RE.match(line)
        if match and len(match.group(1)) == 1:
            h1 = match.group(2)
            break
    if h1 is None:
        results.add("FAIL", "H1 heading", "no level-1 heading in file")
    else:
        version_tokens_check(results, "H1 heading", h1, expected)

    # Structure: every jump link must resolve to a heading.
    anchors = heading_slugs(body)
    links = [a for line in prose_lines(body) for a in ANCHOR_LINK_RE.findall(line)]
    broken = sorted({a for a in links if a not in anchors})
    if broken:
        results.add("FAIL", "jump links", "broken: %s" % ", ".join("#" + a for a in broken))
    else:
        results.add("PASS", "jump links", "%d jump links resolve" % len(links))

    # Structure: release date line.
    date_match = DATE_LINE_RE.search(body)
    file_date = parse_date(date_match.group(1)) if date_match else None
    if file_date is None:
        results.add("FAIL", "release date", "no 'Month DD, YYYY' date line under the title")
    else:
        results.add("PASS", "release date", "%s" % file_date.isoformat())

    # Structure: index entry exists exactly once, shows the version, and has the same date.
    index_path = os.path.join(args.repo, stream["indexFile"])
    has_vuln = stream.get("vulnerabilityReport") is not None
    if not os.path.exists(index_path):
        results.add("FAIL", "index file", "missing %s" % stream["indexFile"])
    else:
        stem = os.path.splitext(file_name)[0]
        link_re = re.compile(r"\]\([^)]*?" + re.escape(stem) + r"(?:\.md)?\)")
        entries = [line for line in read_text(index_path).splitlines() if link_re.search(line)]
        if len(entries) == 0:
            results.add("FAIL", "index entry", "no link to %s in %s" % (file_name, stream["indexFile"]))
        elif len(entries) > 1:
            results.add("FAIL", "index entry", "%d links to %s; expected exactly one" % (len(entries), file_name))
        else:
            entry = entries[0]
            if expected not in entry:
                results.add("FAIL", "index entry", "entry does not show %s: %s" % (expected, entry.strip()))
            else:
                results.add("PASS", "index entry", "one entry shows %s" % expected)
            date_in_index = INDEX_DATE_RE.search(entry)
            if date_in_index:
                index_date = parse_date(date_in_index.group(1))
                if index_date is None:
                    results.add("FAIL", "index date", "unreadable date: %s" % date_in_index.group(1))
                elif file_date and index_date != file_date:
                    results.add("FAIL", "index date", "index %s differs from file %s" % (index_date, file_date))
                else:
                    results.add("PASS", "index date", "matches release file")
            elif has_vuln:
                results.add("FAIL", "index date", "index entry has no 'Release Date:' value")

    # Structure and completeness: vulnerability report section, when the stream has one.
    rows = None
    if has_vuln:
        vuln_path = os.path.join(args.repo, stream["vulnerabilityReport"])
        if not os.path.exists(vuln_path):
            results.add("FAIL", "vulnerability report", "missing %s" % stream["vulnerabilityReport"])
        else:
            section = vulnerability_section(read_text(vuln_path), expected)
            if section is None:
                if input_cves:
                    results.add("FAIL", "vulnerability report", "no '## %s' section but input lists %d CVEs" % (expected, len(input_cves)))
                else:
                    results.add("PASS", "vulnerability report", "no CVEs in input; no section required")
            else:
                rows = vulnerability_rows(section)
                vuln_date_match = VULN_DATE_RE.search(section)
                vuln_date = parse_date(vuln_date_match.group(1)) if vuln_date_match else None
                if vuln_date is None:
                    results.add("FAIL", "vulnerability date", "no 'Release date:' line in section")
                elif file_date and vuln_date != file_date:
                    results.add("FAIL", "vulnerability date", "report %s differs from release file %s" % (vuln_date, file_date))
                else:
                    results.add("PASS", "vulnerability date", "matches release file")

    # Completeness: ticket IDs in the release file must equal those in the dev input.
    if not input_tickets:
        results.add("WARN", "ticket IDs", "no ticket IDs found in dev input")
    else:
        output_tickets = extract_tickets(release_text, ticket_prefixes)
        missing = sorted(input_tickets - output_tickets)
        extra = sorted(output_tickets - input_tickets)
        problems = [("FAIL", "dropped from release notes: %s" % ", ".join(missing))] if missing else []
        problems += [("FAIL", "in release notes but not in dev input: %s" % ", ".join(extra))] if extra else []
        results.emit("ticket IDs", problems, "%d ticket IDs match dev input exactly" % len(input_tickets))

    for conflict in input_conflicts:
        results.add("FAIL", "input severity", conflict)

    # Completeness: CVEs, severities and CRITICAL/HIGH coverage.
    page_cves = set(CVE_RE.findall(release_text))
    if rows is not None:
        problems = []
        for cve in sorted(input_cves):
            occurrences = rows.get(cve, [])
            if not occurrences:
                problems.append(("FAIL", "%s missing from vulnerability report" % cve))
                continue
            if len(occurrences) > 1:
                problems.append(("FAIL", "%s appears %d times in vulnerability report; expected once" % (cve, len(occurrences))))
                continue
            (report_sev, report_title), input_sev = occurrences[0], input_severity[cve]
            if report_sev is None:
                problems.append(("FAIL", "%s has no severity in vulnerability report" % cve))
            elif input_sev is None:
                problems.append(("WARN", "%s: input gives no severity; report shows %s. Reviewer must confirm, not guessed" % (cve, report_sev)))
            elif report_sev != input_sev:
                problems.append(("FAIL", "%s severity mismatch: input %s, report %s" % (cve, input_sev, report_sev)))
            if report_title is not None and (not report_title or report_title.upper() == "TBD"):
                problems.append(("FAIL", "%s has missing or TBD Problem Title in vulnerability report" % cve))
        extra_report = sorted(set(rows) - input_cves)
        if extra_report:
            problems.append(("FAIL", "in vulnerability report but not in input: %s" % ", ".join(extra_report)))
        extra_page = sorted(page_cves - input_cves)
        if extra_page:
            problems.append(("FAIL", "in release notes but not in input: %s" % ", ".join(extra_page)))
        for cve in sorted(input_cves):
            if input_severity[cve] in ("CRITICAL", "HIGH") and cve not in page_cves:
                problems.append(("FAIL", "%s (%s) missing from release notes" % (cve, input_severity[cve])))
        results.emit("CVE parity and severity", problems, "%d CVEs match input; severities match" % len(input_cves))
    else:
        problems = []
        missing = sorted(input_cves - page_cves)
        extra = sorted(page_cves - input_cves)
        if missing:
            problems.append(("FAIL", "CVEs missing from release notes: %s" % ", ".join(missing)))
        if extra:
            problems.append(("FAIL", "CVEs in release notes but not in input: %s" % ", ".join(extra)))
        results.emit("CVE parity", problems, "%d CVEs match input" % len(input_cves))

    return finish(results, args.report)


if __name__ == "__main__":
    sys.exit(main())
