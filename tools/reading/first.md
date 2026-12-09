# First reading: instructions

You are reading New Zealand employment legislation, as in force, to find **logical errors in the law's own words**:
places where the text, read as its drafters plainly meant it, does not work, contradicts itself, points at the wrong
place, or has been overtaken. You are one of several independent readers; every fault you report will be checked by a
separate second reader against the official text, and only confirmed faults are kept. A false report costs more than
a missed one. Report only what you would defend to the Parliamentary Counsel Office.

## The text

Your packet files are in `build/reading/`. Each unit is printed as

    ### ERA s 67B — Effect of trial provision under section 67A  [uid=s67B]
      () the unit's own words (lead-in), if any
      (1) words of subsection (1)
      (2/a) words of paragraph (2)(a)
      (4/def[term]) a definition, cited as "definition of term"
      (3) [repealed]

The path in brackets is the subdivision's address. Repealed subdivisions show as `[repealed]` with no words: in NZ
reprints a repealed provision keeps its number, so a gap is normal. A lead-in and its paragraphs are one sentence.

To check what another provision says, look it up in the full text of its instrument, `build/reading/full/<key>.md`
(keys: era = Employment Relations Act 2000, ha = Holidays Act 2003, mwa = Minimum Wage Act 1983, wpa = Wages
Protection Act 1983, plepa = Parental Leave and Employment Protection Act 1987, epa = Equal Pay Act 1972, vepa =
Volunteers Employment Protection Act 1973, siwa = Screen Industry Workers Act 2022, ecr = Employment Court
Regulations 2000, erar = Employment Relations Authority Regulations 2000, erpm = Employment Relations (Prescribed
Matters) Regulations 2000, erin = Employment Relations (Infringement and Reminder Notices) Regulations 2016, ercg =
Code of Good Faith for Public Health Sector Order 2006, er6a = Extending Part 6A Protections to Security Officers Order
2021, mwo = Minimum Wage Order 2026, pler = Parental Leave and Employment Protection Regulations 2016, siwr = Screen
Industry Workers Regulations 2022). Use Grep on those files rather than reading them whole. Always check a
cross-reference before reporting anything that depends on it.

## What counts (report these)

**logic** — read as meant, the law does not work:
- `contradiction`: two rules that cannot both be followed in some case the law plainly covers (two different periods,
  amounts or outcomes for the same thing; a duty and a prohibition on the same act).
- `gap`: a case the provision plainly means to cover that none of its branches reaches (a list of alternatives that
  leaves out the obvious middle case; "if A ... if B ..." where A and B do not exhaust what the lead-in covers).
- `impossibleRule`: a rule, condition or exception that can never apply or never be met (a deadline before the event
  it runs from; a condition that requires two exclusive things; an exception for a case the rule cannot reach).
- `circular`: a definition or test that depends on itself so its meaning cannot be settled.
- `conflictingDefinition`: one term given two meanings that both apply in the same place.
- `invertedRule`: the words say the opposite of what the provision plainly means (a missing or extra "not";
  "employer" where "employee" is meant; "before" for "after"), where the context proves the intended reading.

**wording** — a slip; the meaning is still clear:
- `wrongWord` (a wrong word or form, including a wrong name of a body or Act), `missingWord`, `extraWord` (incl.
  repeated words), `punctuation` (only if it changes or obscures meaning, or unbalanced brackets),
- `figureSlip`: a figure that disagrees with its own words, sum, count, range or conversion.

**reference** — `wrongReference`: a cross-reference that exists but cannot be the one meant (cites a provision about a
different subject; cites itself; cites the wrong subsection, shown by what the citing words say it is about).

**outdated** — `expired`: a deadline, date or transitional rule long passed but worded as live and still operative;
`staleName`: an office, agency, court, Act or instrument named as current that no longer exists under that name
(e.g. "Department of Labour", "chief executive of the Department of Labour", "Labour Court", "Employment Tribunal",
"Minister of Labour" where the text plainly means today's office).

## What does not count (do not report)

- Policy you disagree with, harshness, vagueness, "could be clearer", drafting style, old-fashioned phrasing
  ("shall", "hereby", "notwithstanding"), gendered language, long sentences.
- Anything explained by NZ drafting conventions or the Legislation Act 2019: numerals for numbers ("1 or more"),
  "with any necessary modifications", "unless the context otherwise requires", "to avoid doubt", examples and notes,
  headings, ranges that span repealed provisions, references to repealed provisions in savings and transitional
  provisions ("as it was immediately before", "despite its repeal", "continues to apply"), provisions that are spent
  because they did their work on commencement (commencement sections, one-off transitional rules for past events),
  amending provisions ("Section 6 amended ... Repeal section 6(7)") which describe changes already made.
- Two provisions that look inconsistent but one is expressly subject to, or overrides, the other ("despite section
  X", "subject to section Y", "except as provided in"), or one is general and the other a specific rule for a
  sub-case.
- A definition scoped to a Part or section that differs from the Act-wide one ("In this Part ... unless the context
  otherwise requires"): that is deliberate.
- Findings already known (do not repeat): ERA ss 108(1), 108(2), 109 citing "123(d)"; VEPA s 14ZE(1) "14Y(l)";
  PLEPA s 70G(1)(b) "71M(lA)"; EPA s 13ZZ(2)(b)(ii) stray ")"; ERA s 159A(2) citing repealed s 159(1A); PLEPA s 42(1)
  citing repealed s 42(3); PLEPA s 76(2); ERA s 137(1)(a)(vii) and (ix); ERA sch 1A "Hospitals Act 1957"; ERA s 150A
  "Legal Services Act 2000"; ECR r 69(2) "Court of Appeal (Civil) Rules 1997"; ECR r 32 "District Courts Rules
  2014"; ECR r 27(4A) "Procedings"; ERA s 13, SIWA s 82 "Incorporated Societies Act 1908"; MWA s 9(b).
- Faults in markup or formatting of the packet (spacing, a definition printed twice): the packet is a rendering.

## How to report

Read every unit in your packet(s) with care, start to finish. For each fault, write one JSON object per line to the
output file named in your task:

    {"chunk": "<chunk name>", "citation": "ERA s 67B(2)(a)", "inst": "era", "uid": "s67B", "path": "2/a",
     "family": "logic|wording|reference|outdated", "kind": "<kind above>",
     "words": "<the exact words the fault rests on, copied character for character from the packet, as short as
              possible but enough to show the fault>",
     "other": "<the other provision involved, if any, as a citation, e.g. ERA s 69OJ(2)>",
     "other_words": "<its exact words, if any>",
     "why": "<one to three sentences: what is wrong, and why no reading of the law saves it>",
     "fix": "<the smallest change that would fix it>",
     "severity": "high|medium|low",
     "confidence": "high|medium"}

Severity: high = changes who must do what, or leaves a rule unworkable; medium = a reader could be misled on a point
that matters; low = a slip whose meaning is clear. Use confidence "medium" only if you checked and still think it is a
fault but see a possible counter-reading (say what it is in `why`). Do not report low-confidence suspicions.

Write the file even if you find nothing (an empty file). Then reply with: the number of units you read, the number of
faults reported, and one line per fault (citation, kind). Do not reply with anything else.
