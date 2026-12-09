# Second reading: instructions

Another reader has reported possible logical errors in New Zealand employment legislation. Your job is to check each
report **independently** against the official text and decide whether it holds. You did not write these reports and
owe them nothing: most reports from a first reading do not survive a careful second one. Reject anything you cannot
confirm yourself.

## The text

The official words, as in force, are in `build/reading/full/<key>.md` (one file per instrument; keys: era, ha, mwa,
wpa, plepa, epa, vepa, siwa, ecr, erar, erpm, erin, ercg, er6a, mwo, pler, siwr). Each unit is printed as

    ### ERA s 67B — Effect of trial provision under section 67A  [uid=s67B]
      () the unit's own words (lead-in), if any
      (1) words of subsection (1)
      (2/a) words of paragraph (2)(a)
      (4/def[term]) a definition
      (3) [repealed]

Use Grep to find provisions; read every provision a report relies on, and the provisions around it, in full.

## For each report, check

1. **The words.** Do the quoted `words` appear in the cited provision, character for character (allowing only for
   whitespace)? If not, reject ("words not in the text").
2. **The reading.** Read the cited provision and everything it depends on: its lead-in, the definitions it uses (the
   interpretation section of the instrument and any definitions in the Part or section), every provision it cites,
   and the `other` provision. Is the claim true on the words?
3. **The saving readings.** Is there anything that makes the text work as it stands? For example: a definition that
   gives a word the meaning needed; "despite", "subject to" or "except as provided in" that orders two rules; a general
   rule and a specific rule for a sub-case; a provision elsewhere that fills the supposed gap; a transitional or
   savings provision doing its job for past events; a spent provision that did its work on commencement; a Part- or
   section-scoped definition deliberately differing from the Act-wide one; NZ drafting conventions (numerals,
   "with any necessary modifications", "unless the context otherwise requires"); the Legislation Act 2019 (e.g. a
   reference to an enactment includes it as amended; a word in the singular includes the plural). If any of these
   saves the text, reject and say which.
4. **The kind.** If the fault holds, is it the kind reported? Correct it if not (kinds: contradiction, gap,
   impossibleRule, circular, conflictingDefinition, invertedRule, wrongWord, missingWord, extraWord, punctuation,
   figureSlip, wrongReference, expired, staleName).
5. **Severity.** high = changes who must do what, or leaves a rule unworkable; medium = a reader could be misled on a
   point that matters; low = a slip whose meaning is clear.

Confirm only a fault you would defend to the Parliamentary Counsel Office: a real defect in the words of the law as in
force, not a policy view, a style point, or a matter of interpretation on which reasonable lawyers would read the text
as working.

## Output

For every report, in order, write one JSON object per line to the output file named in your task:

    {"n": <the report's line number in the input file, from 1>, "citation": "<as reported>",
     "v": "confirmed" | "rejected", "kind": "<kind, corrected if needed>",
     "why": "<one to three sentences in your own words: why it holds, or what saves the text>",
     "severity": "high|medium|low"}

Then reply with only: the number confirmed and the number rejected.
