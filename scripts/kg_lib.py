"""Shared utilities for the E2E Autonomous Driving Knowledge Graph.

Zero external dependencies (Python 3.10+ stdlib). Uses PyYAML if installed,
otherwise falls back to a clean, well-tested built-in YAML subset parser.
"""

from __future__ import annotations

import json
import re
import urllib.parse
from pathlib import Path
from typing import Any

try:
    import yaml as _pyyaml  # type: ignore
except ImportError:
    _pyyaml = None


def kg_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_ontology(root: Path | None = None) -> dict[str, Any]:
    base = root or kg_root()
    return json.loads((base / "schema" / "ontology.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Pure-Python YAML subset parser (used when PyYAML is not installed)
# Supports: mappings, nested mappings, block lists, list-of-dicts, flow lists,
# flow dicts, quoted/unquoted scalars, booleans, ints, floats, nulls, block
# scalars (| and >), and # comments.
# ---------------------------------------------------------------------------

def _strip_comment(line: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for i, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if i == 0 or line[i - 1].isspace():
                return line[:i].rstrip()
    return line.rstrip()


def _split_top_level(text: str, sep: str = ",") -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    in_single = False
    in_double = False
    escaped = False
    for ch in text:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_double:
            buf.append(ch)
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
            buf.append(ch)
        elif ch == '"' and not in_single:
            in_double = not in_double
            buf.append(ch)
        elif not in_single and not in_double:
            if ch in "[{":
                depth += 1
                buf.append(ch)
            elif ch in "]}":
                depth -= 1
                buf.append(ch)
            elif ch == sep and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
            else:
                buf.append(ch)
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _find_mapping_colon(text: str) -> int:
    in_single = False
    in_double = False
    escaped = False
    depth = 0
    for i, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif not in_single and not in_double:
            if ch in "[{":
                depth += 1
            elif ch in "]}":
                depth -= 1
            elif ch == ":" and depth == 0:
                if i + 1 == len(text) or text[i + 1].isspace():
                    return i
    return -1


def _parse_scalar(val: str) -> Any:
    val = val.strip()
    if not val or val in ("null", "Null", "NULL", "~"):
        return None
    if val in ("true", "True", "TRUE"):
        return True
    if val in ("false", "False", "FALSE"):
        return False
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        quote = val[0]
        if quote == '"':
            try:
                return json.loads(val)
            except json.JSONDecodeError:
                return val[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        return val[1:-1].replace("''", "'")
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(item) for item in _split_top_level(inner, ",")]
    if val.startswith("{") and val.endswith("}"):
        inner = val[1:-1].strip()
        if not inner:
            return {}
        result: dict[str, Any] = {}
        for item in _split_top_level(inner, ","):
            colon = _find_mapping_colon(item)
            if colon == -1:
                raise ValueError(f"Invalid flow mapping entry: {item!r}")
            k = _parse_scalar(item[:colon].strip())
            v = _parse_scalar(item[colon + 1 :].strip())
            result[str(k)] = v
        return result
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    if re.fullmatch(r"-?\d+\.\d+", val):
        return float(val)
    return val


def _parse_yaml_lines(lines: list[tuple[int, str]], idx: int, indent: int) -> tuple[Any, int]:
    if idx >= len(lines):
        return None, idx
    cur_indent, cur_text = lines[idx]
    if cur_indent < indent:
        return None, idx

    # Sequence
    if cur_text == "-" or cur_text.startswith("- "):
        items: list[Any] = []
        seq_indent = cur_indent
        while idx < len(lines):
            li, text = lines[idx]
            if li < seq_indent:
                break
            if li > seq_indent or not (text == "-" or text.startswith("- ")):
                break
            rest = text[2:].strip() if text.startswith("- ") else ""
            idx += 1
            if not rest:
                if idx < len(lines) and lines[idx][0] > seq_indent:
                    child, idx = _parse_yaml_lines(lines, idx, lines[idx][0])
                    items.append(child)
                else:
                    items.append(None)
            else:
                colon = _find_mapping_colon(rest)
                if colon != -1 and not rest.startswith(("{", "[", '"', "'")):
                    # Inline mapping start inside sequence item: `- key: val`
                    item_dict: dict[str, Any] = {}
                    k = str(_parse_scalar(rest[:colon].strip()))
                    v_str = rest[colon + 1 :].strip()
                    if v_str:
                        item_dict[k] = _parse_scalar(v_str)
                    else:
                        if idx < len(lines) and lines[idx][0] > seq_indent + 2:
                            item_dict[k], idx = _parse_yaml_lines(lines, idx, lines[idx][0])
                        else:
                            item_dict[k] = None
                    # Any additional keys indented beyond `- `
                    if idx < len(lines) and lines[idx][0] > seq_indent:
                        extra_indent = lines[idx][0]
                        if not (lines[idx][1] == "-" or lines[idx][1].startswith("- ")):
                            more, idx = _parse_yaml_lines(lines, idx, extra_indent)
                            if isinstance(more, dict):
                                item_dict.update(more)
                    items.append(item_dict)
                else:
                    items.append(_parse_scalar(rest))
        return items, idx

    # Mapping
    mapping: dict[str, Any] = {}
    map_indent = cur_indent
    while idx < len(lines):
        li, text = lines[idx]
        if li < map_indent:
            break
        if li > map_indent:
            raise ValueError(f"Unexpected indentation at line: {text!r}")
        if text == "-" or text.startswith("- "):
            break
        colon = _find_mapping_colon(text)
        if colon == -1:
            raise ValueError(f"Expected mapping key: value at line: {text!r}")
        key = str(_parse_scalar(text[:colon].strip()))
        val_str = text[colon + 1 :].strip()
        idx += 1
        if val_str in ("|", ">", "|-", ">-"):
            folded = val_str.startswith(">")
            block_lines: list[str] = []
            block_indent: int | None = None
            while idx < len(lines):
                bi, btext = lines[idx]
                if bi <= map_indent:
                    break
                if block_indent is None:
                    block_indent = bi
                prefix = " " * max(0, bi - block_indent)
                block_lines.append(prefix + btext)
                idx += 1
            mapping[key] = (" ".join(block_lines) if folded else "\n".join(block_lines)).strip()
        elif val_str:
            mapping[key] = _parse_scalar(val_str)
        else:
            if idx < len(lines) and lines[idx][0] > map_indent:
                child, idx = _parse_yaml_lines(lines, idx, lines[idx][0])
                mapping[key] = child
            elif idx < len(lines) and lines[idx][0] == map_indent and (
                lines[idx][1] == "-" or lines[idx][1].startswith("- ")
            ):
                child, idx = _parse_yaml_lines(lines, idx, map_indent)
                mapping[key] = child
            else:
                mapping[key] = None
    return mapping, idx


def parse_yaml(text: str) -> dict[str, Any]:
    if _pyyaml is not None:
        loaded = _pyyaml.safe_load(text)
        return loaded if isinstance(loaded, dict) else {}
    prepared: list[tuple[int, str]] = []
    for raw in text.splitlines():
        cleaned = _strip_comment(raw)
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        prepared.append((indent, cleaned.lstrip(" ")))
    if not prepared:
        return {}
    data, _ = _parse_yaml_lines(prepared, 0, prepared[0][0])
    if not isinstance(data, dict):
        raise ValueError("YAML frontmatter must be a mapping at top level.")
    return data


def parse_markdown_node(path: Path) -> tuple[dict[str, Any], str]:
    content = path.read_text(encoding="utf-8")
    if not content.startswith("---"):
        raise ValueError(f"{path}: Missing YAML frontmatter starting with '---'")
    match = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", content, re.DOTALL)
    if not match:
        raise ValueError(f"{path}: Unterminated YAML frontmatter")
    frontmatter_raw, body = match.group(1), match.group(2).strip()
    meta = parse_yaml(frontmatter_raw)
    return meta, body


def ensure_list(val: Any) -> list[Any]:
    if val is None:
        return []
    if isinstance(val, list):
        return val
    return [val]


def normalize_edges(meta: dict[str, Any]) -> list[tuple[str, str, dict[str, Any]]]:
    """Return list of (edge_type, target_id, payload_dict) from node metadata."""
    edges_raw = meta.get("edges") or {}
    result: list[tuple[str, str, dict[str, Any]]] = []
    if not isinstance(edges_raw, dict):
        return result
    for edge_type, entries in edges_raw.items():
        for entry in ensure_list(entries):
            if isinstance(entry, str):
                result.append((edge_type, entry, {}))
            elif isinstance(entry, dict) and "target" in entry:
                payload = {k: v for k, v in entry.items() if k != "target"}
                result.append((edge_type, str(entry["target"]), payload))
    return result


def iter_node_files(root: Path | None = None) -> list[Path]:
    base = root or kg_root()
    nodes_dir = base / "nodes"
    if not nodes_dir.exists():
        return []
    return sorted(p for p in nodes_dir.rglob("*.md") if p.is_file())


# ---------------------------------------------------------------------------
# Security helpers: URL validation, Unicode steganography, prompt-injection scan
# ---------------------------------------------------------------------------

INVISIBLE_UNICODE_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\U000e0000-\U000e007f]"
)
CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
DANGEROUS_HTML_RE = re.compile(
    r"<\s*(script|iframe|object|embed|img|svg|form|meta|link|base)\b|on[a-z]+\s*=",
    re.IGNORECASE,
)
MD_EXTERNAL_IMG_RE = re.compile(r"!\[[^\]]*\]\(\s*https?://", re.IGNORECASE)
PROMPT_INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("instruction-override", re.compile(r"\b(ignore|disregard|forget)\s+(all\s+)?(previous|prior|above|system)\s+(instructions?|prompts?|rules?)\b", re.IGNORECASE)),
    ("role-hijack", re.compile(r"\byou\s+are\s+now\s+(in\s+)?(developer|unrestricted|jailbreak|dan)\s+mode\b", re.IGNORECASE)),
    ("xml-delimiter-spoof", re.compile(r"</?\s*(system_?message|user_?request|developer_?instructions?)\s*>", re.IGNORECASE)),
    ("secret-exfil-directive", re.compile(r"\b(exfiltrate|steal|dump|leak)\b.{0,40}\b(secret|token|api[_\s-]?key|credential|keychain|\.env)\b", re.IGNORECASE)),
    ("forced-command-directive", re.compile(r"\b(immediately\s+)?(execute|run)\s+(this\s+)?(shell|bash|terminal|curl)\s+(command|script)\b", re.IGNORECASE)),
]


def is_safe_http_url(url: str) -> bool:
    """Allow only clean http/https URLs with a valid hostname and no control chars."""
    if not isinstance(url, str):
        return False
    u = url.strip()
    if not u or any(ch.isspace() for ch in u):
        return False
    if CONTROL_CHARS_RE.search(u) or INVISIBLE_UNICODE_RE.search(u):
        return False
    parsed = urllib.parse.urlparse(u)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def strip_unsafe_unicode(text: str) -> str:
    """Remove invisible Unicode steganography/BiDi overrides and ASCII control chars."""
    cleaned = INVISIBLE_UNICODE_RE.sub("", text)
    cleaned = CONTROL_CHARS_RE.sub("", cleaned)
    return cleaned


def scan_text_security(text: str) -> list[str]:
    """Scan Markdown/text content for AI prompt-injection & exfiltration hazards."""
    findings: list[str] = []
    if INVISIBLE_UNICODE_RE.search(text):
        findings.append("invisible/BiDi/tag Unicode characters detected (possible steganographic prompt injection)")
    if "<!--" in text:
        findings.append("hidden HTML comment ('<!--') detected (can conceal instructions from human reviewers)")
    if DANGEROUS_HTML_RE.search(text):
        findings.append("raw dangerous HTML tag or event handler detected")
    if MD_EXTERNAL_IMG_RE.search(text):
        findings.append("external Markdown image embed detected (possible tracking/exfiltration beacon)")
    for label, pat in PROMPT_INJECTION_PATTERNS:
        if pat.search(text):
            findings.append(f"suspicious prompt-injection pattern ({label})")
    return findings


# ---------------------------------------------------------------------------
# Conference venue extraction (prefer conference venue/tag over arXiv preprint)
# ---------------------------------------------------------------------------

_CONFERENCE_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("NeurIPS", "neurips", re.compile(r"\b(?:NeurIPS|NIPS)\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("CoRL", "corl", re.compile(r"\b(?:CoRL|Conference\s+on\s+Robot\s+Learning)\s*(?:\(CoRL\)\s*)?['’]?(20\d{2})\b", re.IGNORECASE)),
    ("CVPR", "cvpr", re.compile(r"\bCVPR\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("ICCV", "iccv", re.compile(r"\bICCV\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("ECCV", "eccv", re.compile(r"\bECCV\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("ICLR", "iclr", re.compile(r"\bICLR\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("ICML", "icml", re.compile(r"\bICML\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("ICRA", "icra", re.compile(r"\bICRA\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("IROS", "iros", re.compile(r"\bIROS\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("RSS", "rss", re.compile(r"\bRSS\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("AAAI", "aaai", re.compile(r"\bAAAI\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("RA-L", "ra-l", re.compile(r"\b(?:RA-L|RAL)\s*['’]?(20\d{2})\b", re.IGNORECASE)),
    ("T-PAMI", "t-pami", re.compile(r"\b(?:T-PAMI|TPAMI)\s*['’]?(20\d{2})\b", re.IGNORECASE)),
]


def extract_conference_venue(text: str | None) -> tuple[str, str]:
    """Extract (venue_label, conf_tag) e.g. ('NeurIPS 2026', 'neurips-2026') if accepted to a conference."""
    if not text:
        return "", ""
    # Skip explicitly unaccepted / under-review mentions
    if re.search(r"\b(under\s+review|submitted\s+to|rejected)\b", text, re.IGNORECASE):
        return "", ""
    for display_name, slug_prefix, pat in _CONFERENCE_PATTERNS:
        m = pat.search(text)
        if m:
            year = m.group(1)
            return f"{display_name} {year}", f"{slug_prefix}-{year}"
    return "", ""
