#!/usr/bin/env python3
"""Automated Harvester for the E2E Autonomous Driving Knowledge Graph.

Pulls new candidate papers from arXiv API + Semantic Scholar citation feeds and
new engineering posts from curated RSS/Atom feeds in sources.json. Deduplicates
against built/graph.db and inbox/triage.md, then appends fresh candidates to
inbox/triage.md for human/agent review.

Pure Python 3 stdlib (zero external dependencies).
"""

from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import ipaddress
import json
import re
import socket
import sqlite3
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from kg_lib import extract_conference_venue, is_safe_http_url, kg_root, scan_text_security, strip_unsafe_unicode

USER_AGENT = "e2e-ad-kg-harvester/1.0 (+local-research-kg)"
MAX_RESPONSE_BYTES = 5 * 1024 * 1024  # 5 MiB cap per feed/API response


def _assert_public_https_url(url: str) -> None:
    """Block non-HTTPS schemes and private/loopback/link-local SSRF targets."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError(f"Blocked non-HTTPS or malformed URL: {url!r}")
    host = parsed.hostname.strip().lower()
    if host in ("localhost", "localhost.localdomain") or host.endswith(".local"):
        raise ValueError(f"Blocked local hostname: {host!r}")
    try:
        infos = socket.getaddrinfo(host, parsed.port or 443, type=socket.SOCK_STREAM)
    except OSError:
        # Let urlopen report standard DNS errors if offline
        return
    for info in infos:
        ip_str = info[4][0]
        ip = ipaddress.ip_address(ip_str)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            raise ValueError(f"Blocked private/internal IP {ip_str} for host {host!r}")


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        resolved = urllib.parse.urljoin(req.full_url, newurl)
        _assert_public_https_url(resolved)
        return super().redirect_request(req, fp, code, msg, headers, resolved)


_HTTP_OPENER = urllib.request.build_opener(_SafeRedirectHandler())


def _http_get(url: str, timeout: int = 20) -> bytes:
    _assert_public_https_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with _HTTP_OPENER.open(req, timeout=timeout) as resp:
        data = resp.read(MAX_RESPONSE_BYTES + 1)
        if len(data) > MAX_RESPONSE_BYTES:
            raise ValueError(f"Response exceeded {MAX_RESPONSE_BYTES} byte safety limit: {url}")
        return data


def _safe_parse_xml(raw: bytes) -> ET.Element:
    head = raw[:4096].lower()
    if b"<!doctype" in head or b"<!entity" in head:
        raise ValueError("Blocked XML containing DOCTYPE/ENTITY declaration")
    return ET.fromstring(raw)


def _clean_text(text: str | None, max_len: int = 280) -> str:
    if not text:
        return ""
    cleaned = strip_unsafe_unicode(text)
    cleaned = re.sub(r"<!--.*?-->", " ", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    # Neutralize Markdown image beacons and raw HTML angle brackets
    cleaned = cleaned.replace("![", "[img:").replace("<", "(").replace(">", ")")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


def _sanitize_candidate_text(raw_title: str | None, raw_snippet: str | None) -> tuple[str, str, bool]:
    """Return (clean_title, clean_snippet, flagged_for_prompt_injection)."""
    findings = scan_text_security(f"{raw_title or ''}\n{raw_snippet or ''}")
    flagged = any("prompt-injection" in f or "steganographic" in f for f in findings)
    title = _clean_text(raw_title, 200)
    snippet = (
        "[Snippet redacted: suspicious prompt-injection pattern detected — inspect original URL directly]"
        if flagged
        else _clean_text(raw_snippet, 280)
    )
    return title, snippet, flagged


def _infer_stage_hint(title: str, abstract: str, default: str = "full-stack") -> str:
    blob = f"{title} {abstract}".lower()
    if any(k in blob for k in ("grpo", "dpo", "ppo", "reinforcement learning", "post-training", "reward model", "rlhf", "rlaif", "closed-loop rl", "test-time")):
        return "post-training"
    if any(k in blob for k in ("world model", "pre-training", "pretraining", "masked", "4d occupancy", "video generation", "self-supervised")):
        return "pre-training"
    if any(k in blob for k in ("vla", "vision-language-action", "chain-of-thought", "cot", "distill", "fine-tuning", "sft", "diffusion", "flow matching", "tokenizer")):
        return "mid-training"
    return default


def _load_existing_keys(root: Path) -> tuple[set[str], set[str]]:
    known_arxiv: set[str] = set()
    known_urls: set[str] = set()

    db_path = root / "built" / "graph.db"
    if db_path.exists():
        conn = sqlite3.connect(db_path)
        for (aid, url) in conn.execute("SELECT arxiv_id, url FROM nodes"):
            if aid:
                known_arxiv.add(aid.split("v")[0].strip())
            if url:
                known_urls.add(url.strip().rstrip("/"))
        conn.close()

    triage_path = root / "inbox" / "triage.md"
    if triage_path.exists():
        text = triage_path.read_text(encoding="utf-8")
        for m in re.findall(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", text):
            known_arxiv.add(m)
        for m in re.findall(r"\((https?://[^)\s]+)\)", text):
            known_urls.add(m.strip().rstrip("/"))

    return known_arxiv, known_urls


def harvest_arxiv(
    queries: list[dict[str, Any]],
    cutoff: dt.datetime,
    known_arxiv: set[str],
    known_urls: set[str],
) -> list[dict[str, Any]]:
    ns = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
    results: list[dict[str, Any]] = []
    seen_batch: set[str] = set()

    for qcfg in queries:
        params = urllib.parse.urlencode({
            "search_query": qcfg["query"],
            "start": 0,
            "max_results": qcfg.get("max_results", 15),
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        })
        url = f"https://export.arxiv.org/api/query?{params}"
        try:
            raw = _http_get(url)
            xml_root = _safe_parse_xml(raw)
        except Exception as exc:
            print(f"[WARN] arXiv query '{qcfg['name']}' failed: {exc}", file=sys.stderr)
            continue

        for entry in xml_root.findall("atom:entry", ns):
            id_text = (entry.findtext("atom:id", "", ns) or "").strip()
            m = re.search(r"(\d{4}\.\d{4,5})", id_text)
            if not m:
                continue
            aid = m.group(1)
            if aid in known_arxiv or aid in seen_batch:
                continue
            abs_url = f"https://arxiv.org/abs/{aid}"
            if abs_url in known_urls:
                continue

            pub_str = (entry.findtext("atom:published", "", ns) or "").strip()
            try:
                pub_dt = dt.datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
            except ValueError:
                pub_dt = dt.datetime.now(dt.timezone.utc)
            if pub_dt < cutoff:
                continue

            title, summary, flagged = _sanitize_candidate_text(
                entry.findtext("atom:title", "", ns),
                entry.findtext("atom:summary", "", ns),
            )
            comment = (entry.findtext("arxiv:comment", "", ns) or "").strip()
            venue_label, venue_tag = extract_conference_venue(comment)
            stage_hint = _infer_stage_hint(title, summary, qcfg.get("default_stage_hint", "full-stack"))
            seen_batch.add(aid)
            results.append({
                "kind": "paper",
                "date": pub_dt.date().isoformat(),
                "title": title,
                "url": abs_url,
                "arxiv_id": aid,
                "venue": venue_label,
                "venue_tag": venue_tag,
                "source": venue_label or f"arXiv ({qcfg['name']})",
                "stage_hint": stage_hint,
                "snippet": summary,
                "flagged": flagged,
            })
        time.sleep(0.5)

    return results


def harvest_semantic_scholar(
    seeds: list[dict[str, Any]],
    cutoff: dt.datetime,
    known_arxiv: set[str],
    known_urls: set[str],
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    seen_batch: set[str] = set()
    min_year = cutoff.year

    for seed in seeds:
        aid = seed.get("arxiv_id")
        if not aid:
            continue
        url = (
            f"https://api.semanticscholar.org/graph/v1/paper/ARXIV:{aid}/citations"
            "?fields=citingPaper.title,citingPaper.year,citingPaper.publicationDate,"
            "citingPaper.externalIds,citingPaper.url,citingPaper.abstract&limit=25"
        )
        try:
            raw = _http_get(url)
            payload = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            print(f"[WARN] Semantic Scholar seed '{seed['title']}' failed: {exc}", file=sys.stderr)
            continue

        for item in payload.get("data", []):
            cp = item.get("citingPaper") or {}
            year = cp.get("year") or 0
            if year < min_year:
                continue
            pub_date_str = cp.get("publicationDate") or f"{year}-01-01"
            try:
                pub_dt = dt.datetime.fromisoformat(pub_date_str).replace(tzinfo=dt.timezone.utc)
                if pub_dt < cutoff:
                    continue
            except ValueError:
                pass

            ext = cp.get("externalIds") or {}
            c_aid = ext.get("ArXiv")
            c_url = f"https://arxiv.org/abs/{c_aid}" if c_aid else (cp.get("url") or "")
            if not c_url or not is_safe_http_url(c_url):
                continue
            dedup_key = c_aid or c_url.rstrip("/")
            if (c_aid and c_aid in known_arxiv) or c_url.rstrip("/") in known_urls or dedup_key in seen_batch:
                continue

            title, abstract, flagged = _sanitize_candidate_text(cp.get("title"), cp.get("abstract"))
            seen_batch.add(dedup_key)
            results.append({
                "kind": "paper",
                "date": pub_date_str,
                "title": title,
                "url": c_url,
                "arxiv_id": c_aid or "",
                "source": f"S2 citing {seed['title']}",
                "stage_hint": _infer_stage_hint(title, abstract),
                "snippet": abstract,
                "flagged": flagged,
            })
        time.sleep(1.0)

    return results


def _parse_feed_date(text: str | None) -> dt.datetime | None:
    if not text:
        return None
    text = text.strip()
    try:
        parsed = email.utils.parsedate_to_datetime(text)
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)
    except Exception:
        pass
    try:
        parsed = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)
    except Exception:
        return None


def harvest_rss(
    feeds: list[dict[str, Any]],
    cutoff: dt.datetime,
    known_urls: set[str],
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    seen_batch: set[str] = set()

    for feed in feeds:
        try:
            raw = _http_get(feed["url"])
            xml_root = _safe_parse_xml(raw)
        except Exception as exc:
            print(f"[WARN] RSS feed '{feed['name']}' failed: {exc}", file=sys.stderr)
            continue

        keywords = [k.lower() for k in feed.get("keywords", [])]
        entries: list[tuple[str, str, str, str]] = []

        # RSS 2.0
        for item in xml_root.findall(".//item"):
            title = item.findtext("title") or ""
            link = (item.findtext("link") or "").strip()
            pub = item.findtext("pubDate") or ""
            desc = item.findtext("description") or ""
            entries.append((title, link, pub, desc))

        # Atom
        atom_ns = {"atom": "http://www.w3.org/2005/Atom"}
        for entry in xml_root.findall("atom:entry", atom_ns):
            title = entry.findtext("atom:title", "", atom_ns)
            link_el = entry.find("atom:link[@rel='alternate']", atom_ns) or entry.find("atom:link", atom_ns)
            link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
            pub = entry.findtext("atom:published", "", atom_ns) or entry.findtext("atom:updated", "", atom_ns)
            desc = entry.findtext("atom:summary", "", atom_ns) or entry.findtext("atom:content", "", atom_ns)
            entries.append((title, link, pub, desc))

        for title, link, pub_str, desc in entries:
            # Social RSS feeds (e.g. Bluesky) often omit <title> and put the post in <description>.
            raw_title = (title or "").strip()
            if not raw_title and desc:
                first_line = re.sub(r"<[^>]+>", " ", desc).strip().splitlines()[0]
                raw_title = re.sub(r"\s+", " ", first_line)[:120].strip()

            # Prefer canonical embedded paper/blog link from social posts when present
            canonical_link = link.strip()
            c_arxiv_id = ""
            if "bsky.app/" in canonical_link and desc:
                found_urls = re.findall(r"https://[^\s<>\"')]+", desc)
                for fu in found_urls:
                    fu_clean = fu.rstrip(".,;:!)")
                    if not is_safe_http_url(fu_clean):
                        continue
                    am = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", fu_clean)
                    if am:
                        c_arxiv_id = am.group(1)
                        canonical_link = f"https://arxiv.org/abs/{c_arxiv_id}"
                        break
                    if any(dom in fu_clean for dom in ("kesai.eu/", "substack.com/", "blog.comma.ai/", "github.com/", "nvidia.com/", "waymo.com/", "wayve.ai/")):
                        canonical_link = fu_clean
                        break

            norm_link = canonical_link.rstrip("/")
            if not norm_link or not is_safe_http_url(norm_link) or norm_link in known_urls or norm_link in seen_batch:
                continue
            pub_dt = _parse_feed_date(pub_str)
            if pub_dt and pub_dt < cutoff:
                continue
            blob = f"{raw_title} {desc}".lower()
            if keywords and not any(k in blob for k in keywords):
                continue
            clean_title, clean_desc, flagged = _sanitize_candidate_text(raw_title, desc)
            seen_batch.add(norm_link)
            results.append({
                "kind": "paper" if c_arxiv_id else "blog",
                "date": pub_dt.date().isoformat() if pub_dt else dt.date.today().isoformat(),
                "title": clean_title,
                "url": norm_link,
                "arxiv_id": c_arxiv_id,
                "source": feed["name"],
                "stage_hint": _infer_stage_hint(clean_title, clean_desc, "engineering"),
                "snippet": clean_desc,
                "flagged": flagged,
            })

    return results


def append_to_triage(root: Path, candidates: list[dict[str, Any]]) -> Path:
    triage_path = root / "inbox" / "triage.md"
    triage_path.parent.mkdir(parents=True, exist_ok=True)
    if not triage_path.exists():
        triage_path.write_text(
            "# Triage Queue — E2E Autonomous Driving KG\n\n"
            "> Candidates harvested from arXiv, Semantic Scholar, and AV engineering blogs.\n"
            "> Review and ask your agent: *\"Ingest items X, Y from inbox/triage.md into the KG.\"*\n",
            encoding="utf-8",
        )

    if not candidates:
        return triage_path

    today = dt.date.today().isoformat()
    lines = [f"\n## Harvested {today} ({len(candidates)} new candidate(s))\n"]
    candidates.sort(key=lambda c: (c["kind"], c["date"]), reverse=True)
    for c in candidates:
        flag_note = " ⚠️ [FLAGGED-UNTRUSTED]" if c.get("flagged") else ""
        tag = f"[{c['kind']} | {c['stage_hint']}]"
        lines.append(f"- [ ] **{c['title']}** {tag}{flag_note} ({c['date']} · {c['source']}) — [link]({c['url']})")
        if c["snippet"]:
            lines.append(f"  > {c['snippet']}")

    with triage_path.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return triage_path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Harvest new E2E AD papers and engineering blogs")
    parser.add_argument("--days", type=int, default=30, help="Lookback window in days (default: 30)")
    parser.add_argument("--skip-arxiv", action="store_true")
    parser.add_argument("--skip-s2", action="store_true", help="Skip Semantic Scholar citation lookup")
    parser.add_argument("--skip-rss", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Print candidates without modifying inbox/triage.md")
    parser.add_argument("--json-out", default="", help="Optional path to write harvested candidates as JSON for auto_ingest.py")
    args = parser.parse_args(argv)

    root = kg_root()
    sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=args.days)
    known_arxiv, known_urls = _load_existing_keys(root)

    candidates: list[dict[str, Any]] = []
    if not args.skip_arxiv:
        candidates.extend(harvest_arxiv(sources.get("arxiv_queries", []), cutoff, known_arxiv, known_urls))
    if not args.skip_s2:
        # Update known sets with arXiv batch so S2 doesn't duplicate freshly harvested arXiv papers
        for c in candidates:
            if c["arxiv_id"]:
                known_arxiv.add(c["arxiv_id"])
            known_urls.add(c["url"].rstrip("/"))
        candidates.extend(
            harvest_semantic_scholar(sources.get("semantic_scholar_seeds", []), cutoff, known_arxiv, known_urls)
        )
    if not args.skip_rss:
        candidates.extend(harvest_rss(sources.get("rss_feeds", []), cutoff, known_urls))

    print(f"Found {len(candidates)} new deduplicated candidate(s) (last {args.days} days).")
    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(candidates, indent=2), encoding="utf-8")
        print(f"Wrote candidate JSON to {out_p}")
    if args.dry_run:
        for c in candidates:
            print(f"  - [{c['kind']}|{c['stage_hint']}] ({c['date']}) {c['title']} -> {c['url']}")
        return

    triage_path = append_to_triage(root, candidates)
    print(f"Updated {triage_path.relative_to(root)}")


if __name__ == "__main__":
    main()
