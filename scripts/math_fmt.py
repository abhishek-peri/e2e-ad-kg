#!/usr/bin/env python3
"""Zero-dependency math typesetter for e2e-ad-kg (.pptx DrawingML + HTML).

Converts ASCII-math (and optional LaTeX commands) into structured rich runs:
  list[tuple[str, str]]  where style in {"normal", "sub", "sup"}

Designed for 100% compatibility across Microsoft PowerPoint, Apple Keynote,
Google Slides, LibreOffice, and browsers using native baseline superscripts /
subscripts and standard Unicode mathematical symbols.
"""

from __future__ import annotations

import re

GREEK_MAP = {
    "alpha": "α",
    "beta": "β",
    "gamma": "γ",
    "delta": "δ",
    "epsilon": "ε",
    "eps": "ε",
    "zeta": "ζ",
    "eta": "η",
    "theta": "θ",
    "iota": "ι",
    "kappa": "κ",
    "lambda": "λ",
    "mu": "μ",
    "nu": "ν",
    "xi": "ξ",
    "pi": "π",
    "rho": "ρ",
    "sigma": "σ",
    "tau": "τ",
    "phi": "φ",
    "chi": "χ",
    "psi": "ψ",
    "omega": "ω",
    "Gamma": "Γ",
    "Delta": "Δ",
    "Theta": "Θ",
    "Lambda": "Λ",
    "Xi": "Ξ",
    "Pi": "Π",
    "Sigma": "Σ",
    "Phi": "Φ",
    "Psi": "Ψ",
    "Omega": "Ω",
}

ACCENT_COMBINING = {
    "hat": "\u0302",    # circumflex (Q̂, p̂, τ̂)
    "bar": "\u0304",    # macron (ᾱ, s̄, r̄)
    "tilde": "\u0303",  # tilde (w̃, z̃, f̃)
    "dot": "\u0307",    # dot above (Ẏ)
}

GREEK_PATTERN = re.compile(
    r"(?<![A-Za-z])(" + "|".join(sorted(GREEK_MAP.keys(), key=len, reverse=True)) + r")(?![A-Za-z])"
)

# Matches accent suffixes on math symbols: Q_hat, alpha_bar, p_hat_ego, z_tilde_{t+d}, v_hat^act, mu_hat_i
ACCENT_PATTERN = re.compile(
    r"(?<![A-Za-z])([A-Za-z]+|[" + "".join(GREEK_MAP.values()) + r"])_(hat|bar|tilde|dot)(?![A-Za-z])"
)


def _replace_latex_basics(expr: str) -> str:
    """Normalize optional backslash LaTeX tokens into clean Unicode / ASCII-math."""
    s = expr
    # \mathcal{L} -> L, \mathbb{E} -> E, \text{foo} -> foo
    s = re.sub(r"\\mathbb\{E\}", "𝔼", s)
    s = re.sub(r"\\mathbb\{R\}", "ℝ", s)
    s = re.sub(r"\\mathcal\{N\}", "𝒩", s)
    s = re.sub(r"\\mathcal\{([A-Za-z])\}", r"\1", s)
    s = re.sub(r"\\(?:text|mathrm|operatorname)\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\(hat|bar|tilde|dot)\{([^}]+)\}", r"\2_\1", s)
    s = re.sub(r"\\frac\{([^}]+)\}\{([^}]+)\}", r"(\1) / (\2)", s)
    for k, v in (
        (r"\sum", "∑"),
        (r"\prod", "∏"),
        (r"\sqrt", "√"),
        (r"\leq", "≤"),
        (r"\le", "≤"),
        (r"\geq", "≥"),
        (r"\ge", "≥"),
        (r"\neq", "≠"),
        (r"\approx", "≈"),
        (r"\sim", "∼"),
        (r"\in", "∈"),
        (r"\cup", "∪"),
        (r"\cap", "∩"),
        (r"\to", "→"),
        (r"\rightarrow", "→"),
        (r"\leftarrow", "←"),
        (r"\leftrightarrow", "↔"),
        (r"\times", "×"),
        (r"\cdot", "·"),
        (r"\Vert", "‖"),
        (r"\|", "‖"),
    ):
        s = s.replace(k, v)
    # Strip remaining \greek -> greek
    s = re.sub(r"\\(" + "|".join(GREEK_MAP.keys()) + r")\b", r"\1", s)
    return s


def _normalize_math_symbols(expr: str, full_equation: bool = True) -> str:
    """Convert Greek names, accents, and math operators to clean Unicode symbols."""
    s = _replace_latex_basics(expr)

    # 1. Operators & relations
    s = s.replace("<->", "↔").replace("->", "→").replace("<-", "←")
    s = s.replace("<=", "≤").replace(">=", "≥").replace("!=", "≠")
    s = s.replace("||", "‖")
    s = re.sub(r"\bsqrt\(", "√(", s)
    s = re.sub(r"\bsum(?=[_\s(])", "∑", s)
    s = re.sub(r"\bprod(?=[_\s(])", "∏", s)

    if full_equation:
        s = re.sub(r"\s+\*\s+", " · ", s)
        s = re.sub(r"(?<=[A-Za-z0-9α-ωΑ-Ω)\]])\*(?=[A-Za-z0-9α-ωΑ-Ω(\[])", " · ", s)
        s = re.sub(r"\s+in\s+", " ∈ ", s)
        s = re.sub(r"\s+U\s+", " ∪ ", s)
        s = re.sub(r"(?<![A-Za-z0-9_])~\s*", " ∼ ", s)
        s = re.sub(r"\s+-\s+", " − ", s)
        # Expectation E[...] / E_{...} (keep E_M / E_ego / E_phi as Latin E!) and Normal N(...)
        s = re.sub(r"(?<![A-Za-z])E(?=\[|_\{)", "𝔼", s)
        s = re.sub(r"(?<=[=\s])N\(", "𝒩(", s)
        # Multi-space double spaces for clause separation
        s = re.sub(r"  +", "   ", s)

    # 2. Greek letters (before accent application so alpha_bar -> α_bar -> ᾱ)
    s = GREEK_PATTERN.sub(lambda m: GREEK_MAP[m.group(1)], s)

    # 3. Accents: single-char symbols get combining diacritic (Q_hat -> Q̂, α_bar -> ᾱ);
    # multi-char identifiers like DYN_hat become hat(DYN) for crisp cross-platform rendering.
    def _apply_accent(m: re.Match[str]) -> str:
        base, acc = m.group(1), m.group(2)
        if len(base) == 1:
            return base + ACCENT_COMBINING[acc]
        return f"{acc}({base})"

    s = ACCENT_PATTERN.sub(_apply_accent, s)

    # Clean up remaining double underscores (rare)
    return s


def _read_script_group(s: str, pos: int) -> tuple[str, int]:
    """Read a subscript/superscript payload starting immediately after `_` or `^`."""
    n = len(s)
    if pos >= n:
        return "", pos
    if s[pos] == "{":
        depth = 1
        j = pos + 1
        while j < n and depth > 0:
            if s[j] == "{":
                depth += 1
            elif s[j] == "}":
                depth -= 1
            j += 1
        return s[pos + 1 : j - 1], j
    # Optional leading sign or simple token (e.g., -1, 0:T, t+k, ego, PPO, *)
    if s[pos] == "*":
        return "*", pos + 1
    m = re.match(r"([+-]?[A-Za-z0-9α-ωΑ-Ω]+(?:[:\-][A-Za-z0-9α-ωΑ-Ω]+)*)", s[pos:])
    if m:
        return m.group(1), pos + len(m.group(1))
    # Fallback: parenthesized superscript like ^(1)
    if s[pos] == "(":
        end = s.find(")", pos + 1)
        if end != -1 and end - pos <= 8:
            return s[pos : end + 1], end + 1
    return s[pos], pos + 1


def parse_math_runs(expr: str, full_equation: bool = True) -> list[tuple[str, str]]:
    """Parse an equation string into [(text, style)] runs where style is normal|sub|sup."""
    if not expr:
        return []
    s = _normalize_math_symbols(expr, full_equation=full_equation)
    runs: list[tuple[str, str]] = []
    buf: list[str] = []

    def flush() -> None:
        if buf:
            txt = "".join(buf)
            if runs and runs[-1][1] == "normal":
                runs[-1] = (runs[-1][0] + txt, "normal")
            else:
                runs.append((txt, "normal"))
            buf.clear()

    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        # Treat trailing `*` immediately after a variable/Greek letter as superscript star (e.g. a*, tau*, P*)
        if ch == "*" and i > 0 and (s[i - 1].isalpha() or s[i - 1] in GREEK_MAP.values()) and (i + 1 == n or not s[i + 1].isalnum()):
            flush()
            runs.append(("∗", "sup"))
            i += 1
            continue

        if ch in ("_", "^") and i + 1 < n and s[i + 1] not in (" ", "\t", ")", "]", "}"):
            # Don't turn snake_case prose identifiers with multiple underscores in non-equation text unless clearly math
            if not full_equation and ch == "_":
                # Keep obvious code identifiers like nav_train untouched if preceding word is >= 4 lowercase chars
                prev_word = re.search(r"[a-z]{4,}$", "".join(buf))
                if prev_word:
                    buf.append(ch)
                    i += 1
                    continue
            flush()
            style = "sub" if ch == "_" else "sup"
            grp, next_i = _read_script_group(s, i + 1)
            # Recursively normalize symbols inside braces (e.g., _{tau in C} -> τ ∈ C)
            grp_clean = _normalize_math_symbols(grp, full_equation=True)
            # Strip any nested single braces
            grp_clean = grp_clean.replace("{", "").replace("}", "")
            if grp_clean:
                runs.append((grp_clean, style))
            i = next_i
            continue

        buf.append(ch)
        i += 1

    flush()
    return runs


def format_math_plain_unicode(expr: str) -> str:
    """Compact plain-text preview (for CLI/logging)."""
    parts = []
    for txt, st in parse_math_runs(expr, full_equation=True):
        if st == "sup":
            parts.append(f"^({txt})" if len(txt) > 1 else f"^{txt}")
        elif st == "sub":
            parts.append(f"_({txt})" if len(txt) > 1 else f"_{txt}")
        else:
            parts.append(txt)
    return "".join(parts)
