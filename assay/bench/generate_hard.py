"""The harder benchmark variant: same facts and error operators, harder text.

What is harder than the easy variant (every feature is recorded per output, so
results can be broken down by feature):
  alt_format    amounts written as $416.2bn, $416.2B, USD 416.2 billion, ... dollars
  hedge         "about", "roughly", "approximately" before an amount
  short_year    periods written as FY25
  date_period   periods written as "the fiscal year ended September 27, 2025"
  compound      two figures in one sentence
  elliptical    later sentences that drop the company and the period ("Its net income...")
  distractor    sentences with no dollar claim that a good extractor must ignore

Labels stay exact: claims are still planned as data and labelled from the numbers.
The hedge words do not change the rounding rule (the precision written is the
precision used), which is stated in LIMITATIONS.md.
"""

from __future__ import annotations

import random
from datetime import date

from assay.bench.generate import (
    SHORT_NAMES,
    FactIndex,
    FactRef,
    GeneratedClaim,
    GeneratedOutput,
    _coincides_with_known_value,
    _corrupt,
)
from assay.bench.inject import Corruption, number_perturb
from assay.bench.metrics import METRICS
from assay.bench.render import (
    ALT_FORMATS,
    Rendered,
    choose_style,
    render_for_unit,
    restyle,
    within_rounding,
)

OPERATORS = ("number_perturb", "scale_error", "period_shift", "entity_swap")
VERBS = ("reported", "recorded", "posted", "disclosed")
HEDGES = ("about", "roughly", "approximately")
DISTRACTORS = (
    "The results reflect continued execution across its core businesses.",
    "Management highlighted disciplined cost control during the period.",
    "The company also noted ongoing investment in new product development.",
    "Analysts will be watching how these trends develop.",
    "These figures come from the company's annual report.",
    "Headcount rose about 4% over the period, according to management.",
)

DURATION_PERIODS = (
    "in fiscal {fy}",
    "in fiscal year {fy}",
    "for fiscal {fy}",
    "in FY{fy}",
    "in FY{yy}",
    "for the fiscal year ended {date}",
)
INSTANT_PERIODS = (
    "at the end of fiscal {fy}",
    "as of the end of FY{fy}",
    "at the close of FY{yy}",
    "as of {date}",
)


def long_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


def period_phrase(rng: random.Random, kind: str, year: int, period_end: str) -> tuple[str, str]:
    """Returns (phrase, feature name)."""
    options = INSTANT_PERIODS if kind == "instant" else DURATION_PERIODS
    template = rng.choice(options)
    phrase = template.format(fy=year, yy=str(year)[-2:], date=long_date(period_end))
    feature = (
        "date_period" if "{date}" in template else ("short_year" if "{yy}" in template else "")
    )
    return phrase, feature


def _parts_full(items: list[tuple[str, str]]) -> str:
    return " and ".join(f"{label} of {value}" for label, value in items)


def _parts_elliptical(items: list[tuple[str, str]], kind: str) -> str:
    verb = "stood at" if kind == "instant" else "came to"
    return " and ".join(f"its {label} {verb} {value}" for label, value in items)


def generate_hard_output(
    rng: random.Random,
    index: FactIndex,
    split: str,
    output_id: str,
    ticker: str,
    p_bad: float = 0.5,
) -> GeneratedOutput | None:
    years = [y for y in index.company_years(ticker) if len(index.metrics_for(ticker, y)) >= 3]
    if not years:
        return None
    year = rng.choice(years)
    available = index.metrics_for(ticker, year)
    k = min(len(available), rng.choice((3, 4, 5)))
    chosen = rng.sample(available, k)

    corrupt_positions: dict[int, str] = {}
    if rng.random() < p_bad:
        n_errors = 2 if (k >= 4 and rng.random() < 0.3) else 1
        for position in rng.sample(range(k), n_errors):
            corrupt_positions[position] = rng.choice(OPERATORS)

    features: set[str] = set()
    planned: list[tuple[str, FactRef, Rendered, Corruption | None, str]] = []
    for i, metric_name in enumerate(chosen):
        ref = index.get(ticker, metric_name, year)
        assert ref is not None
        style = "per_share" if ref.unit == "USD/shares" else choose_style(ref.value, rng)
        corruption: Corruption | None = None
        if i in corrupt_positions:
            order = [corrupt_positions[i]] + [o for o in OPERATORS if o != corrupt_positions[i]]
            for operator in order:
                corruption = _corrupt(rng, index, ref, style, operator, unambiguous_types=True)
                if corruption is not None:
                    break
        shown = corruption.rendered if corruption else render_for_unit(ref.value, ref.unit, style)
        if rng.random() < 0.5:
            fmt = rng.choice(ALT_FORMATS)
            restyled = restyle(shown, fmt)
            if restyled.text != shown.text:
                features.add("alt_format")
            shown = restyled
        hedge = rng.choice(HEDGES) + " " if rng.random() < 0.2 else ""
        if hedge:
            features.add("hedge")
        planned.append((metric_name, ref, shown, corruption, hedge))

    # group into sentences: neighbours of the same kind may share one sentence
    units: list[list[int]] = []
    i = 0
    while i < len(planned):
        same_kind = (
            i + 1 < len(planned) and METRICS[planned[i][0]].kind == METRICS[planned[i + 1][0]].kind
        )
        if same_kind and rng.random() < 0.35:
            units.append([i, i + 1])
            features.add("compound")
            i += 2
        else:
            units.append([i])
            i += 1

    company = SHORT_NAMES[ticker]
    sentences: list[tuple[str, list[int]]] = []  # (text, indices of the claims it carries)
    phrase_of_claim: dict[int, str] = {}
    last_phrase = ""
    for u, members in enumerate(units):
        kind = METRICS[planned[members[0]][0]].kind
        items = [
            (METRICS[planned[m][0]].label, planned[m][4] + planned[m][2].text) for m in members
        ]
        end_iso = planned[members[0]][1].period_end
        if u > 0 and rng.random() < 0.6:
            features.add("elliptical")
            lead = "At that date, " if kind == "instant" else rng.choice(("", "Over that period, "))
            unit_phrase = last_phrase  # follow-ups inherit the period of the sentence before
            body = _parts_elliptical(items, kind)
            sentence = f"{lead}{body}." if lead else f"{body[0].upper()}{body[1:]}."
        else:
            phrase, feature = period_phrase(rng, kind, year, end_iso)
            unit_phrase = last_phrase = phrase
            if feature:
                features.add(feature)
            verb = rng.choice(VERBS)
            if rng.random() < 0.5:
                sentence = f"{company} {verb} {_parts_full(items)} {phrase}."
            else:
                sentence = (
                    f"{phrase[0].upper()}{phrase[1:]}, {company} {verb} {_parts_full(items)}."
                )
        for m in members:
            phrase_of_claim[m] = unit_phrase
        sentences.append((sentence, members))

    # Internal inconsistency: restate one correct figure with a different, wrong value.
    # The restatement is wrong against the filings AND conflicts with its partner in the
    # same output, so it can be caught without any filing.
    inconsistent: tuple[int, Rendered, str] | None = None
    clean_positions = [m for m, p in enumerate(planned) if p[3] is None]
    if clean_positions and rng.random() < 0.15:
        j = rng.choice(clean_positions)
        j_name, j_ref, _j_shown, _c, _h = planned[j]
        style = "per_share" if j_ref.unit == "USD/shares" else choose_style(j_ref.value, rng)
        bump = number_perturb(
            rng,
            j_ref.value,
            j_ref.unit,
            style,
            company,
            year,
            rng.choice(("medium", "large")),
        )
        if bump is not None and not _coincides_with_known_value(index, j_ref, bump):
            sentence = (
                f"To summarise, {company}'s {METRICS[j_name].label} for the period "
                f"came to {bump.rendered.text}."
            )
            sentences.append((sentence, [len(planned)]))
            planned.append((j_name, j_ref, bump.rendered, bump, ""))
            phrase_of_claim[len(planned) - 1] = phrase_of_claim[j]
            inconsistent = (len(planned) - 1, bump.rendered, f"{output_id}-c{j}")
            features.add("self_contradiction")

    if rng.random() < 0.5:
        for _ in range(rng.choice((1, 2))):
            position = rng.randrange(1, len(sentences) + 1)
            sentences.insert(position, (rng.choice(DISTRACTORS), []))
            features.add("distractor")
    text = " ".join(sentence for sentence, _ in sentences)
    sentence_of_claim = {m: sentence for sentence, members in sentences for m in members}

    claims: list[GeneratedClaim] = []
    for m, (metric_name, ref, shown, corruption, _hedge) in enumerate(planned):
        sentence = sentence_of_claim[m]
        start = text.index(sentence)
        incorrect = not within_rounding(shown.stated_value, shown.rounding_unit, ref.value)
        claims.append(
            GeneratedClaim(
                id=f"{output_id}-c{m}",
                sentence=sentence,
                span_start=start,
                span_end=start + len(sentence),
                ticker=ticker,
                company=company,
                metric=metric_name,
                stated_year=year,
                text_value=shown.text,
                stated_value=shown.stated_value,
                rounding_unit=shown.rounding_unit,
                true_value=ref.value,
                label="incorrect" if incorrect else "correct",
                error_type=(
                    "internal_inconsistency"
                    if inconsistent and inconsistent[0] == m
                    else (str(corruption.error_type) if corruption and incorrect else None)
                ),
                operator=(
                    "self_contradict"
                    if inconsistent and inconsistent[0] == m
                    else (corruption.operator if corruption and incorrect else None)
                ),
                difficulty=corruption.difficulty if corruption and incorrect else None,
                value_source=corruption.value_source if corruption and incorrect else None,
                evidence={
                    "concept": ref.concept,
                    "accession": ref.accession,
                    "period_start": ref.period_start,
                    "period_end": ref.period_end,
                },
                period_text=phrase_of_claim[m],
                partner_id=inconsistent[2] if inconsistent and inconsistent[0] == m else None,
            )
        )
    return GeneratedOutput(
        id=output_id,
        split=split,
        ticker=ticker,
        company=company,
        fiscal_year=year,
        text=text,
        has_error=any(c.label == "incorrect" for c in claims),
        claims=claims,
        features=sorted(features),
    )


def generate_hard_split(
    index: FactIndex, split: str, tickers: list[str], per_company: int, seed: int
) -> list[GeneratedOutput]:
    outputs: list[GeneratedOutput] = []
    for ticker in tickers:
        for n in range(per_company):
            rng = random.Random(f"hard:{seed}:{split}:{ticker}:{n}")
            out = generate_hard_output(rng, index, split, f"{split}-{ticker}-h{n:03d}", ticker)
            if out is not None:
                outputs.append(out)
    return outputs
