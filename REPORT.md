# Logic faults in New Zealand employment legislation

A replication, for New Zealand, of Lexifina's method for US law (<https://lexifina.com/blog/logical-errors-in-us-law>): the official text formalised in Lean 4, the structure and every internal cross-reference proved against it, mechanical checks of the structure, and an LLM reading of every provision for logic faults, kept only when an independent second reading confirms it. Results use the same family / kind / basis taxonomy.

## Corpus

Official XML from the Parliamentary Counsel Office (legislation.govt.nz), as in force at the dates shown.

| Instrument | As at | Units in force | Subdivisions |
|---|---|---:|---:|
| Employment Relations Act 2000 | 2026-07-10 | 630 | 4163 |
| Holidays Act 2003 | 2023-12-20 | 123 | 744 |
| Minimum Wage Act 1983 | 2023-12-20 | 23 | 116 |
| Wages Protection Act 1983 | 2025-11-27 | 24 | 85 |
| Parental Leave and Employment Protection Act 1987 | 2026-07-01 | 144 | 905 |
| Equal Pay Act 1972 | 2025-05-14 | 97 | 935 |
| Volunteers Employment Protection Act 1973 | 2026-09-04 | 72 | 310 |
| Screen Industry Workers Act 2022 | 2022-09-30 | 119 | 902 |
| Employment Court Regulations 2000 | 2026-07-01 | 112 | 536 |
| Employment Relations Authority Regulations 2000 | 2023-12-20 | 45 | 262 |
| Employment Relations (Prescribed Matters) Regulations 2000 | 2026-04-05 | 9 | 3 |
| Employment Relations (Infringement and Reminder Notices) Regulations 2016 | 2016-03-21 | 8 | 0 |
| Employment Relations (Code of Good Faith for Public Health Sector) Order 2006 | 2006-12-22 | 5 | 0 |
| Employment Relations (Extending Part 6A Protections to Security Officers) Order 2021 | 2021-03-29 | 7 | 9 |
| Minimum Wage Order 2026 | 2026-02-16 | 8 | 68 |
| Parental Leave and Employment Protection Regulations 2016 | 2021-03-01 | 24 | 182 |
| Screen Industry Workers (Registrar Functions and Other Prescribed Matters) Regulations 2022 | as made | 9 | 39 |

Internal and cross-instrument references parsed: 4682. Resolved and proved in Lean: 4214; to other enactments (not checked): 374; to repealed provisions: 39 (most in transitional provisions, where that is intended); unresolved by the grammar: 46.

## Results

**85 faults**: 8 proved in Lean, 11 mechanical, 66 from reading. Severity: 21 medium, 64 low, none high. Plus 4 markup errors in the official XML (links that disagree with the words), listed separately.

| Family | Faults | Kinds |
|---|---:|---|
| logic | 13 | impossibleRule 1, contradiction 8, gap 4 |
| reference | 12 | wrongReference 10, refToInactive 2 |
| wording | 41 | missingWord 6, wrongWord 26, extraWord 5, figureSlip 1, punctuation 3 |
| outdated | 19 | staleName 18, expired 1 |

**Basis.** *proved*: the kernel checks evidence from the official structure (`Evidence.check` by `decide`): a cited provision that does not exist, is repealed, sits one level down, or a misprinted `l` for `1`, or unbalanced parentheses. *mechanical*: found by a structural check or the official status of a named enactment, judged on the words. *reading*: found by reading, confirmed by a second, independent reading, then reviewed. Lean records every fault (`NzLaw/Faults.lean`) but certifies only the proved ones.

### Reading: how it ran

The 17 instruments were cut into 23 reading groups (~70k characters each, with the interpretation section). A fresh model instance read each group against `tools/reading/first.md` and reported 77 possible faults. A different fresh instance re-read each report against the full text under `tools/reading/verify.md`, told to reject anything it could not confirm itself and to look for saving readings; it confirmed 66 and rejected 11. I then read every confirmed report with its second reading, and checked the official text myself, with the provisions it cites, for every logic fault and six others (ERA ss 69N, 137, 207, 217, sch 1B cl 20, sch 3 cl 15: 19 reports in all); the collector checks mechanically that every quoted passage occurs in the cited provision. Review kept all 66, lowering three severities (`data/reading_review.json`).

## Logic: read as meant, does the law work?

### EPA s 13PB(6)(c)(i): impossibleRule (medium, reading)

> 60 working days after the date on which the employer’s decision is reversed less the number of working days between the date on which the claim was received and the date on which the employer gave the notice under subsection (4)

Under ss 13PA(2)(b) and 13R an employer may lawfully give the s 13PB(4) notice more than 60 working days after receiving the claim (during a 13R extension). In that case the formula yields a deadline that falls before the reversal date, so on reversal the employer is already out of time and deemed under s 13Q(4) to accept merit; even the catch-up extension in para (e)(ii)/(g), limited to 'the period that was remaining of the existing extension', only brings the deadline back to the reversal date at most, so the employer never gets the unused time the scheme plainly intends to restore. The same formula is repeated in s 13ZZAA(2)(d)(i).

*Fix:* Measure the remaining time from the applicable time limit under s 13PA(2) (60 working days or the extended date) rather than from a fixed 60 working days, e.g. 'the number of working days that remained, on the date of the notice under subsection (4), until the time limit under section 13PA(2)'.

[Official text](https://www.legislation.govt.nz/act/public/1972/118/en/latest/#LMS1439877) · Lean: `NzLaw.Faults.«f_faa7b8e0c731»`

### EPA s 13ZF(4)(c)(vi): contradiction (medium, reading)

> that the final date by which their vote must be cast is also the final date on which employees who are not members of the union may opt out under section 13Y

Section 13Y(2) requires an opt-out notice to be given before (not on) the final date for voting, but the voting process must tell employees that the final voting date is itself the final date on which they may opt out. A non-member who opts out on the final voting date as the mandated notice says they may is out of time under s 13Y(2)(a).

*Fix:* Say that non-members may opt out under section 13Y only before the final date by which their vote must be cast (or amend s 13Y(2) to "on or before").

[Official text](https://www.legislation.govt.nz/act/public/1972/118/en/latest/#LMS427327) · Lean: `NzLaw.Faults.«f_5a90e0e958d1»`

### EPA s 13ZZ(2)(c): contradiction (medium, reading)

> the day before the date on which the union proposes to file the application for a determination is the final date on which the employee may opt out under section 13Y

Section 13Y(2) requires an opt-out notice to be given before the earlier of (a) the final voting date and (b) "the day before the date on which the claimant applies" for a 13ZY(1)(i) determination, so the last permitted day is two days before filing; s 13ZZ(2)(c) requires the union to tell employees that the day before filing is itself the final opt-out date. An employee who relies on the mandated notice and opts out on that day is out of time under s 13Y(2).

*Fix:* In s 13ZZ(2)(c) say the employee must opt out before the day before the proposed filing date (or amend s 13Y(2)(b) to read "the date on which the claimant applies ...").

[Official text](https://www.legislation.govt.nz/act/public/1972/118/en/latest/#LMS427376) · Lean: `NzLaw.Faults.«f_01c36a75192e»`

### EPA s 18A(1): contradiction (medium, reading)

> An Inspector and the employee concerned are the only persons who may bring an action in the Authority against an employer to recover a penalty under section 18.

Section 18(4)(b) lets any person in relation to whom an employer breached the s 13C good-faith duty (e.g. a claimant union, or a co-employer party) bring a penalty action, but s 18A(1) says only an Inspector and the employee concerned may bring any s 18 penalty action against an employer; for a union claimant the two cannot both be followed. Possible counter-reading: s 18(4)(b) as the later, specific provision impliedly displaces s 18A(1), but neither is expressed to be subject to the other.

*Fix:* In s 18A(1) add "Subject to section 18(4)(b)," (or "Except as provided in section 18(4)").

[Official text](https://www.legislation.govt.nz/act/public/1972/118/en/latest/#LMS427188) · Lean: `NzLaw.Faults.«f_a345cf8e435a»`

### ERA s 128(2): gap (medium, reading)

> the Authority must, whether or not it provides for any of the other remedies

Subsection (1) applies the section where either the Authority or the court determines a grievance and lost remuneration, but the mandatory order in (2) and the discretion in (3) are given only to "the Authority", so where the court determines the grievance (e.g. on removal under s 178) neither the duty nor the power is conferred on it. A counter-reading is that on a de novo challenge the court stands in the Authority's place, but that does not cover removal and does not explain the reference to the court in (1).

*Fix:* In subsections (2) and (3), replace "the Authority" with "the Authority or the court".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60371) · Lean: `NzLaw.Faults.«f_2aabece7162a»`

### ERIN sch 1: contradiction (medium, reading)

> Under section 235E of the Employment Relations Act 2000, the maximum aggregate infringement fees you are liable to pay in a 3-month period is $20,000

The form states without qualification that the $20,000 3-month aggregate cap applies to the infringement fees on this notice, but ERA s 235E(2) limits the cap to offences under paragraph (a) or (b) of the definition in s 235A; offences under paragraph (c) (failure to comply with a s 229(1)(d) requirement within the s 229(2A) period) are outside it, so an employer served for a para (c) offence is told of a cap that does not apply. Possible counter-reading: the statement is explanatory text in a form rather than an operative rule, but it is a prescribed statement that misstates the law.

*Fix:* Add 'for infringement offences specified in paragraph (a) or (b) of the definition of infringement offence in section 235A' after '3-month period'.

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2016/67/en/latest/#DLM6736300) · Lean: `NzLaw.Faults.«f_ec0ae1b037c7»`

### ERIN sch 2: contradiction (medium, reading)

> Under section 235E of the Employment Relations Act 2000, the maximum aggregate infringement fees you are liable to pay in a 3-month period is $20,000

The form states without qualification that the $20,000 3-month aggregate cap applies to the infringement fees on the reminder notice, but ERA s 235E(2) limits the cap to offences under paragraph (a) or (b) of the definition in s 235A; offences under paragraph (c) (failure to comply with a s 229(1)(d) requirement within the s 229(2A) period) are outside it, so an employer served for a para (c) offence is told of a cap that does not apply. Possible counter-reading: the statement is explanatory text in a form rather than an operative rule, but it is a prescribed statement that misstates the law.

*Fix:* Add 'for infringement offences specified in paragraph (a) or (b) of the definition of infringement offence in section 235A' after '3-month period'.

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2016/67/en/latest/#DLM6736305) · Lean: `NzLaw.Faults.«f_c2950c79a29c»`

### PLEPA s 27(3) (definition of applicable end date): contradiction (medium, reading)

> if the employee, or the employee’s spouse or partner, qualifies for extended leave under section 23(1)(b)(i)

Section 26(2)(c) expressly provides for a couple where one partner meets the 12-month test and the other meets only the 6-month test. In that case both limbs of the definition apply to each of them, giving two different end dates: 6 months or 12 months. If limb (a) governs, the 12-month partner must finish all extended leave by the time the child is 6 months old, and s 27(6) makes that cut-off override everything else. That defeats the 52-week combined entitlement in s 26(2)(c). Counter-reading: limb (b) could be taken to prevail whenever either partner meets the 12-month test, but nothing in the text says so.

*Fix:* In paragraph (a), after "section 23(1)(b)(i)" insert "and neither of them qualifies for extended leave under section 23(1)(b)(ii)".

[Official text](https://www.legislation.govt.nz/act/public/1987/129/en/latest/#DLM120655) · Lean: `NzLaw.Faults.«f_5b75086de340»`

### PLEPA s 72C(1)(a): gap (medium, reading)

> the date when the spouse or partner becomes sole guardian, as the case may be

Section 72C fixes the date of succession for the two succession events in s 72B, but the second event in s 72B(1)(b) and (2)(b) is now taking permanent primary responsibility for the child, not becoming sole guardian. A spouse or partner can take permanent primary responsibility without becoming sole guardian (the other parent usually stays a guardian), so for that case s 72C(1)(a) gives no date of succession, and 'as the case may be' cannot match the two events.

*Fix:* Replace 'becomes sole guardian' with 'becomes the person who has permanent primary responsibility for the care, development, and upbringing of the child'.

[Official text](https://www.legislation.govt.nz/act/public/1987/129/en/latest/#DLM121780) · Lean: `NzLaw.Faults.«f_323680fa872e»`

### PLER sch 2 form 3: contradiction (medium, reading)

> if paragraph (a) does not apply, no earlier than the date on which the employee first becomes the primary carer in respect of the child

The prescribed information sheet tells non-birth primary carers their leave may begin no earlier than the date they become primary carer, but s 11(b) of the Act lets them start it up to 6 weeks before that date (on 21 days' notice under s 37). The form, which employers must give under s 36, therefore misstates the entitlement; the Act would prevail, but the prescribed text is wrong (counter-reading: the form is explanatory only).

*Fix:* Replace with "up to 6 weeks before the date on which the employee intends to become the primary carer in respect of the child (in any other case), if the employee gives the employer not less than 21 days' notice in writing of that date".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2016/68/en/latest/#DLM6781044) · Lean: `NzLaw.Faults.«f_e98a8be398a5»`

### SIWA sch 4 cl 1(b): gap (medium, reading)

> 1 engager or 1 engager organisation, or more than 1 engager organisation acting jointly (the engager party)

Final offer arbitration under Schedule 4 is the mandatory way to fix disputed terms in enterprise contracts too (ss 74(2), 75(2)), and an enterprise contract may be bargained by more than 1 engager, each of whom remains the party even if an engager organisation acts as agent (s 59(2)). Clause 1(b) provides for 1 engager, or 1 or more engager organisations, but not for 2 or more engagers acting jointly, so a multi-engager enterprise bargaining dispute has no lawful engager party. Possible counter-reading: the engagers could act through an engager organisation, but s 59(2) says that organisation is not the party.

*Fix:* Read "1 engager or more than 1 engager acting jointly, or 1 engager organisation or more than 1 engager organisation acting jointly (the engager party)".

[Official text](https://www.legislation.govt.nz/act/public/2022/52/en/latest/#LMS306788) · Lean: `NzLaw.Faults.«f_34340d64eecd»`

### HA s 52(1): gap (low, reading)

> entered into after 1 April 2004

Sections 52 and 53 are meant to split all employment agreements into new (s 52) and existing (s 53) ones, each of which must confirm the s 50 right, but an agreement entered into on 1 April 2004 itself is neither 'before' nor 'after' that date and so is caught by neither duty. Possible counter-reading: a court might read 'after' as 'on or after', but nothing in the Act or the Legislation Act 2019 says so.

*Fix:* Replace 'after 1 April 2004' with 'on or after 1 April 2004'.

[Official text](https://www.legislation.govt.nz/act/public/2003/129/en/latest/#DLM237133) · Lean: `NzLaw.Faults.«f_a50c731b2807»`

### VEPA s 14Z(b)(ii): contradiction (low, reading)

> during the period of 26 weeks beginning with the day on which any period of the employee's volunteers leave ended

Section 14Z makes the s 14ZB defence available for terminations in a 26-week window starting on the day leave ended, while s 14ZB itself defines the same post-leave window as starting the day after, so the two windows differ by a day at each end and a termination on the last day of the s 14ZB window falls outside s 14Z. Counter-reading: s 14ZB may be read as a self-standing defence not gated by s 14Z, which would leave only an inconsistency in defining the same period.

*Fix:* Align s 14Z(b)(ii) with s 14ZB: "beginning with the day after the date on which any period of the employee's volunteers leave ended".

[Official text](https://www.legislation.govt.nz/act/public/1973/25/en/latest/#DLM410416) · Lean: `NzLaw.Faults.«f_77d0f2b861ed»`

## Reference: does the citation lead where it should?

### ERA s 207(4B): wrongReference (medium, reading)

> Subsection (1) does not apply to a compulsory employer contribution

Subsection (1) is the Governor-General's power to appoint acting Judges and has nothing to do with employer contributions; the exception for a KiwiSaver compulsory employer contribution can only be meant to qualify the bar on paying a superannuation subsidy in subsection (4A).

*Fix:* Replace "Subsection (1)" with "Subsection (4A)".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM61413) · Lean: `NzLaw.Faults.«f_4d5fd5d6fd83»`

### ECR r 34(2): wrongReference (low, reading)

> A summons issued under subclause (1) is served

Subclause (1) does not issue summonses; it says who must serve a summons issued under clause 6 of Schedule 3 of the Act. Summonses are issued under ERA sch 3 cl 6 (and r 33), so the reference cites a provision about service, not issue; the meaning (the summons mentioned in subclause (1)) is clear.

*Fix:* Replace "issued under subclause (1)" with "referred to in subclause (1)" (or "issued under clause 6 of Schedule 3 of the Act").

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034790) · Lean: `NzLaw.Faults.«f_e784d854db51»`

### EPA s 2(1) (definition of agreement): wrongReference (low, reading)

> agreement means any agreement specified in paragraph (d) or paragraph (e) of the definition of the term instrument

The definition depends on paragraphs (d) and (e) of a definition of 'instrument', but s 2(1) no longer contains any definition of 'instrument' (it was repealed), so the cross-reference points at nothing and the defined term has no content. The bare term 'agreement' is not otherwise used in a sense relying on this definition, so the definition is a dead remnant of the pre-2000 regime.

*Fix:* Repeal the definition of agreement (and review the definition of appropriate authority, which also turns on the undefined 'instrument').

[Official text](https://www.legislation.govt.nz/act/public/1972/118/en/latest/#LMS427071) · Lean: `NzLaw.Faults.«f_9bb46adaebf1»`

### ERA s 108(1): wrongReference (low, proved)

> sections 103(1)(d) and 123(d)

Section 123 now has subsections; the remedy of recommendations on harassment is s 123(1)(d). Section 123 has no paragraph (d) at its own level, so '123(d)' should read '123(1)(d)'. The meaning is recoverable but the citation is wrong.

*Fix:* section 123(1)(d)

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60340) · Lean: `NzLaw.Faults.«f_0f4bac060249»`

### ERA s 108(2): wrongReference (low, proved)

> sections 103(1)(d) and 123(d)

Section 123 now has subsections; the remedy of recommendations on harassment is s 123(1)(d). Section 123 has no paragraph (d) at its own level, so '123(d)' should read '123(1)(d)'. The meaning is recoverable but the citation is wrong.

*Fix:* section 123(1)(d)

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60340) · Lean: `NzLaw.Faults.«f_003ba5519070»`

### ERA s 109: wrongReference (low, proved)

> sections 103(1)(e) and 123(d)

Section 123 now has subsections; the remedy of recommendations on harassment is s 123(1)(d). Section 123 has no paragraph (d) at its own level, so '123(d)' should read '123(1)(d)'. The meaning is recoverable but the citation is wrong.

*Fix:* section 123(1)(d)

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60341) · Lean: `NzLaw.Faults.«f_4865e2e1dd58»`

### ERA s 115(d): wrongReference (low, reading)

> the obligation under section 120(1) to provide a statement of reasons for dismissal

Section 120(1) only gives the employee a right to request a statement; the employer's obligation to provide it is imposed by s 120(2). A possible counter-reading is that the obligation is triggered by a request under s 120(1), but the duty itself sits in s 120(2).

*Fix:* Replace "section 120(1)" with "section 120(2)".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60355) · Lean: `NzLaw.Faults.«f_10536af24d60»`

### ERA s 159A(2): refToInactive (low, proved)

> section 159(1) or (1A)

Section 159A(2) tells the Authority to have regard to 's 159(1) or (1A)'; s 159(1A) is repealed, so half the test it points to no longer exists.

*Fix:* section 159(1)

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM3642201) · Lean: `NzLaw.Faults.«f_4d9e16b2e690»`

### ERA s 59C(7): wrongReference (low, reading)

> Subsection (4) does not limit the matters that may be taken into account

Subsection (7) is about the list of 'matters that may be taken into account', which is subsection (6), not subsection (4) (which states when a breach occurs and lists no matters). The parallel provision ERA s 59B(7) correctly reads 'Subsection (6) does not limit the matters ...'.

*Fix:* Replace 'Subsection (4)' with 'Subsection (6)'.

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM59133) · Lean: `NzLaw.Faults.«f_72b9276bab47»`

### PLEPA s 42(1): refToInactive (low, proved)

> subsections (2) and (3)

Section 42(1) is made 'subject to subsections (2) and (3)'; s 42(3) is repealed.

*Fix:* subsection (2)

[Official text](https://www.legislation.govt.nz/act/public/1987/129/en/latest/#DLM120699) · Lean: `NzLaw.Faults.«f_bcd001335846»`

### VEPA s 12(4): wrongReference (low, reading)

> Every determination by a person appointed under subsection (1) shall be final.

Subsection (1) appoints no one; it lets an employer apply to a person appointed under subsection (2), and subsection (2) is the appointing power. The finality rule therefore points at the wrong subsection for the source of the appointment.

*Fix:* Replace "appointed under subsection (1)" with "appointed under subsection (2)" (or "to whom an application is made under subsection (1)").

[Official text](https://www.legislation.govt.nz/act/public/1973/25/en/latest/#DLM410146) · Lean: `NzLaw.Faults.«f_8b05d2192d2f»`

### WPA s 6(1) (definition of recoverable period)(c): wrongReference (low, reading)

> been locked out (within the meaning of that subsection)

"that subsection" has no antecedent: paragraph (b) cites section 81 of the ERA (a whole section, not a subsection), and s 81 defines only "strike". Lockout is defined in ERA s 82, so the cross-reference cannot be the one meant and leaves 'locked out' pointing at a provision that does not define it.

*Fix:* Replace "within the meaning of that subsection" with "within the meaning of section 82 of the Employment Relations Act 2000".

[Official text](https://www.legislation.govt.nz/act/public/1983/143/en/latest/#DLM74834) · Lean: `NzLaw.Faults.«f_e0a633e60f34»`

## Wording: slips whose meaning is still clear

### ERA s 217(1): missingWord (medium, reading)

> Any person who has been convicted of an offence against this Act, and any person against whom an order

Subsection (1) gives a right of appeal both to a person convicted of an offence and to a person against whom an order is made, but the operative words allow an appeal only "against the order", so a convicted person is given no words under which to appeal the conviction or sentence; subsection (2) confirms that (1) is meant to cover offence convictions. Counter-reading: "the order" might be read loosely to include a conviction and sentence.

*Fix:* Replace "against the order" with "against the conviction or sentence or order".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM61435) · Lean: `NzLaw.Faults.«f_909ef5a25bf8»`

### ERA s 69N(1)(c): wrongWord (medium, reading)

> does not provide for redundancy entitlements for those reasons or in those circumstances; or

Joined by "or", paragraph (c) is met whenever the agreement either fails to provide entitlements or fails to expressly exclude them, which is almost always: an agreement that expressly excludes transfer-related redundancy entitlements still satisfies (i), and one that already provides them satisfies (ii), so subs (2)-(3) give an entitlement and a duty to bargain in exactly the cases the agreement has settled. The object in s 69A(3)(b)(i) ("subject to their employment agreements") shows the conditions are meant to be cumulative.

*Fix:* Replace "; or" at the end of s 69N(1)(c)(i) with "; and".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM59651) · Lean: `NzLaw.Faults.«f_7fad494c2379»`

### ERA sch 1B cl 20(2): wrongWord (medium, reading)

> are entitled to be employed by the other employer

Within clause 20, 'the other employer' is the outgoing provider (subcl (1)(a) 'another employer', (1)(b) 'the other employer'), i.e. the very employer whose employees subclause (2) is about; the entitlement plainly meant is to be employed by the incoming 'new employer' of subcl (1)(c), on the terms applying before the old arrangement ended. Possible counter-reading: 'the other employer' read loosely as 'the employer other than the one in (1)(b)', but that clashes with the clause's own use of the same phrase in (1)(b).

*Fix:* Replace "by the other employer" with "by the new employer".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM61765) · Lean: `NzLaw.Faults.«f_370054e1362f»`

### ERA sch 3 cl 15(2): wrongWord (medium, reading)

> against the party bringing the matter or defence before the Authority

Clause 15 is the Employment Court's power to dismiss a frivolous or vexatious matter or defence in proceedings before the court, but subclause (2) aims the costs order at the party who brought it 'before the Authority'. The words were evidently carried over from the Authority's parallel power in sch 2 cl 12A; in a challenge the party bringing the matter or defence before the court need not be the party who brought anything before the Authority, so the words misidentify the party liable.

*Fix:* Replace "before the Authority" with "before the court" (or delete the words).

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM62212) · Lean: `NzLaw.Faults.«f_2591feb71333»`

### ERAR sch 1 form 4: extraWord (medium, reading)

> whether the third party was notified within the relevant 90-day notification period (see section 115A(6) of the Employment Relations Act 2000)

Section 115A(6) no longer defines a '90-day' notification period for employees: the relevant notification period is the applicable employee notification period, which under s 114(7)(a) is 12 months for a sexual harassment grievance under s 103(1)(d). The form still calls the period cited in s 115A(6) the 'relevant 90-day notification period', which misstates the period for an employee's notification in that case.

*Fix:* Replace "relevant 90-day notification period" with "relevant notification period".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/186/en/latest/#DLM8240) · Lean: `NzLaw.Faults.«f_1bf179d28c0b»`

### VEPA s 14ZM(6)(b): missingWord (medium, reading)

> subject to such terms, if any, as the Employment Court, in the circumstances of each case, thinks fit.

The lead-in gives the power to grant relief to both the Authority and the Court, but paragraph (b) lets only the Employment Court set the terms, so when the Authority grants relief the terms are those the Court (which is not seized of the matter) thinks fit. Subsections (3) to (6)(a) consistently name both bodies, showing the omission is a slip.

*Fix:* Replace "as the Employment Court" with "as the Employment Relations Authority or the Employment Court".

[Official text](https://www.legislation.govt.nz/act/public/1973/25/en/latest/#DLM410445) · Lean: `NzLaw.Faults.«f_8e4869120233»`

### ECR r 27(4A): wrongWord (low, mechanical)

> Subclause (4) is subject to section 18 of the Trans-Tasman Procedings Act 2010 in the case of a defendant as defined i

Misspells the Trans-Tasman Proceedings Act 2010 ('Procedings').

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034765)

### ECR r 31B(1)(e): wrongWord (low, reading)

> there in nothing in the convention’s provisions

"in" is plainly a slip for "is"; as printed the paragraph has no verb. The meaning (nothing in the convention prevents the plaintiff using it) is clear.

*Fix:* Replace "there in nothing" with "there is nothing".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034774) · Lean: `NzLaw.Faults.«f_d6df90dbe519»`

### ECR sch 1 form 12: wrongWord (low, reading)

> To the Registrar of the Employment Court And to to the above-named defendant Issues [Describe from the defendant’s perspective

Form 12 is the defendant's management memorandum (r 58(2)), signed by counsel for the defendant and served on the plaintiff (r 58(3)), yet it is addressed to 'the above-named defendant', i.e. to its own author. It was evidently copied from form 11 (plaintiff's memorandum) without changing the addressee.

*Fix:* In form 12 replace 'And to to the above-named defendant' with 'And to the above-named plaintiff'.

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034852) · Lean: `NzLaw.Faults.«f_14a065f51c0c»`

### ECR sch 1 form 16: figureSlip (low, reading)

> *who was born on the day of 20,

The charging document's date-of-birth blank pre-prints the century as '20', so a defendant born before 2000 (almost every adult defendant) cannot be described without altering the form; the '20' prefix suits the date of the alleged offence and the dating line, not a date of birth. Counter-reading: the asterisk marks the item as optional and cl 1(3) saves an incorrect date of birth, but the printed figure is still wrong for its purpose.

*Fix:* Replace 'who was born on the day of 20,' with 'who was born on [date of birth],' (or remove the pre-printed century).

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034852) · Lean: `NzLaw.Faults.«f_623cad7a7e83»`

### ECR sch 1 form 1AA: missingWord (low, reading)

> 30 (or the appropriate number if the court has given an extension for an overseas party) days after the date on which you were served this statement of claim

The notice to the defendant in form 1AA gives 30 (or 50) 'days' to file a statement of defence, while r 19(2)(a) and r 31E(2) give 30 and 50 'clear days' (forms 1 and 2 correctly say 'clear days'); the form therefore states a shorter period than the regulations allow. Form 2C's '30 (or 50 ...) days' has the same discrepancy. Counter-reading: following the form only makes a defendant file earlier, so the harm is limited.

*Fix:* In form 1AA insert 'clear' before 'days' in both the 30-day and 50-day lines (and likewise in form 2C).

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034852) · Lean: `NzLaw.Faults.«f_cd5cc3782bce»`

### ECR sch 1 form 4: wrongWord (low, reading)

> This statement of defence is filed by , on behalf of the above-named plaintiff

Form 4 is the statement of defence (r 20), filed by or for the defendant; the alternative filing line says it is filed on behalf of the plaintiff. The parallel lines in every other form name the party filing the document, so 'plaintiff' is plainly a slip for 'defendant'.

*Fix:* Replace 'on behalf of the above-named plaintiff' with 'on behalf of the above-named defendant' in form 4.

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034852) · Lean: `NzLaw.Faults.«f_a8a77e54741d»`

### ECR sch 1 form 9: wrongWord (low, reading)

> To the above-named plaintiff (or respondent)

The application for a verification order is made by one party against the opposing party, and the form itself frames the alternatives as plaintiff/defendant ('I am the above-named defendant (or plaintiff)'; 'requiring the above-named plaintiff (or defendant)'). The addressee's alternative 'respondent' is a slip for 'defendant'.

*Fix:* Replace '(or respondent)' with '(or defendant)' in the addressee line of form 9.

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034852) · Lean: `NzLaw.Faults.«f_60699aa50dbd»`

### ECR sch 1 forms 11, 12 and 13: extraWord (low, reading)

> And to to

The address lines of forms 11 and 12 ('And to to the above-named defendant') and form 13 ('And to to the Registrar of the Employment Court') repeat 'to'; every other form reads 'And to the ...'. Counter-reading considered: a rendering artefact, but the repetition appears identically in the full text in three places.

*Fix:* Delete the second 'to' in each of the three address lines.

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034852) · Lean: `NzLaw.Faults.«f_51911fa9ee4c»`

### EPA s 13ZF(4)(c)(v): wrongWord (low, reading)

> the employee’s employment contract will be varied

The Act (and the ERA it adopts) uses the defined term "employment agreement", and s 13ZM(2) varies the employment agreement; "employment contract" is the superseded Employment Contracts Act 1991 term and is not defined here. The parallel notice in s 13ZZ(2)(b)(ii) correctly says "employment agreement will be varied".

*Fix:* Replace "employment contract" with "employment agreement".

[Official text](https://www.legislation.govt.nz/act/public/1972/118/en/latest/#LMS427327) · Lean: `NzLaw.Faults.«f_d42f8cf9e29f»`

### EPA s 13ZZ(2)(b)(ii): punctuation (low, proved)

> the employee’s employment agreement will be varied and the employee will lose the right to bring their own claim relating to pay equity); and

The subparagraph closes a parenthesis that neither it nor its lead-in opens: '...relating to pay equity); and'. A stray ')' or a lost '('.

*Fix:* delete the ')' after 'pay equity'

[Official text](https://www.legislation.govt.nz/act/public/1972/118/en/latest/#LMS427376) · Lean: `NzLaw.Faults.«f_af696f3bf6eb»`

### EPA sch 1 cl 1(1) (definition of existing unlawful discrimination claim, para (a)): wrongWord (low, reading)

> under section 2A of the principal Act

Schedule 1 is part of the Equal Pay Act 1972 itself, where "the principal Act" is undefined; the phrase is carried over from the amending Act and plainly means this Act (s 2A of the Equal Pay Act 1972). Everywhere else the schedule says "this Act".

*Fix:* Replace "the principal Act" with "this Act".

[Official text](https://www.legislation.govt.nz/act/public/1972/118/en/latest/#LMS427204) · Lean: `NzLaw.Faults.«f_866714a147de»`

### ERA s 110A(2): wrongWord (low, reading)

> For the purposes of subsection (1), conduct described in that section is engaged in

The conduct is described in subsection (1) of s 110A, which the same sentence has just named; "that section" should be "that subsection". The parallel provision s 110AB(2) uses "that subsection".

*Fix:* Replace "that section" with "that subsection".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM1602758) · Lean: `NzLaw.Faults.«f_88085be4a48c»`

### ERA s 113B(3): missingWord (low, reading)

> c is the average ordinary weekly earnings for the year of last increase

Subsection (2) and the definition of b both compare first-quarter figures, but c refers to earnings "for the year of last increase" without "the first quarter of", which could be read as an annual figure and gives a different percentage. The comparison in subsection (2) shows the first-quarter figure is meant; a reader could resolve it from context, which is why this is not a logic fault.

*Fix:* Read "c is the amount of average ordinary weekly earnings for the first quarter of the year of last increase".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#LMS1576386) · Lean: `NzLaw.Faults.«f_455ba9d34f7f»`

### ERA s 131(1)(b): wrongWord (low, reading)

> any payments of any such wages or other money has been made

The plural subject "payments" does not agree with the singular verb "has"; either "payment" or "have" is meant. The meaning is still clear.

*Fix:* Replace "payments" with "payment".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60376) · Lean: `NzLaw.Faults.«f_eb3590f01762»`

### ERA s 137(1)(b): punctuation (low, reading)

> by the Authority or a member or officer of the Authority.

Paragraph (b) ends with a full stop although paragraph (c) follows as a further alternative under the same lead-in, so (c) seems cut off from the sentence; (b) should end with "; or".

*Fix:* Replace the full stop at the end of paragraph (b) with "; or".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60387) · Lean: `NzLaw.Faults.«f_3702b8c6b4d5»`

### ERA s 161(1)(h): wrongWord (low, reading)

> whether the constitution of a union, or of an incorporated society that wishes to register as a union, comply with

The subject is the singular "the constitution" (of a union or of a society), so the verb should be "complies"; "comply" is the wrong form. The meaning is still clear.

*Fix:* Replace "comply with" with "complies with".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60939) · Lean: `NzLaw.Faults.«f_e2026180a454»`

### ERA s 182(3)(b): wrongWord (low, reading)

> the person seeking the election is not seeking a hearing de novo

A party makes an election under s 179; it does not seek one. Everywhere else (ss 179(3)(b), 179(4), 181(1), 182(1), 182(2)(b)) the phrase is "the person/party making the election"; the meaning is clear.

*Fix:* Replace "person seeking the election" with "person making the election".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60974) · Lean: `NzLaw.Faults.«f_02def7667066»`

### ERA s 201(2): extraWord (low, reading)

> If 2 or more of them are both appointed on the same day

"Both" can refer only to two persons, but the subsection covers "2 or more" Judges appointed on the same day; the word is left over from an earlier two-person wording. The meaning is clear.

*Fix:* Delete "both".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM61404) · Lean: `NzLaw.Faults.«f_a4f525ced9c2»`

### ERA s 214(1): wrongWord (low, reading)

> a collective employment agreement

The Act defines and uses "collective agreement"; "collective employment agreement" is not a term the Act uses anywhere else (it blends the Act's term with the Employment Contracts Act 1991's "collective employment contract"). The meaning is clear.

*Fix:* Replace "collective employment agreement" with "collective agreement".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM61425) · Lean: `NzLaw.Faults.«f_ea4b1de57323»`

### ERA s 214A(1): wrongWord (low, reading)

> a collective employment agreement

Same slip as s 214(1): the Act's defined term is "collective agreement"; "collective employment agreement" is undefined and used nowhere else. The meaning is clear.

*Fix:* Replace "collective employment agreement" with "collective agreement".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM61429) · Lean: `NzLaw.Faults.«f_79c59cea492a»`

### ERA s 222D(1): extraWord (low, reading)

> at least 2 or more of the proceedings

"At least 2" and "2 or more" say the same thing; the doubled expression is redundant, as the parallel subsection (2) ("at least 2 proceedings") shows. The meaning is clear.

*Fix:* Delete "or more".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM7133706) · Lean: `NzLaw.Faults.«f_12c842fbfd17»`

### ERA s 251(3): wrongWord (low, reading)

> the Chief of the Employment Authority

There is no 'Employment Authority'; the body is the Employment Relations Authority and its head is defined and referred to everywhere else, including s 251(2) one subsection earlier, as 'the Chief of the Authority'. The meaning is clear but the office is misnamed.

*Fix:* Replace "Chief of the Employment Authority" with "Chief of the Authority".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM61499) · Lean: `NzLaw.Faults.«f_6c301a8d1e43»`

### ERA sch 1AA cl 13: punctuation (low, reading)

> section 67A (as it was immediately before it was replaced by section 36) of the 2018 Act

The closing bracket is misplaced, so the words literally refer to 'section 67A ... of the 2018 Act' (the amending Act has no relevant s 67A) and leave 'section 36' without an Act; the intended reference is s 67A of this Act as it was before replacement by s 36 of the 2018 Act, as the clause's other references ('sections 36 and 37 of the 2018 Act') show.

*Fix:* Move the bracket: "section 67A (as it was immediately before it was replaced by section 36 of the 2018 Act)".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#LMS148715) · Lean: `NzLaw.Faults.«f_0d26e8210751»`

### ERA sch 1AA cl 16: missingWord (low, reading)

> came to the notice of the employee, whichever is later, after the commencement

The conditional clause 'if the date on which the action ... occurred or came to the notice of the employee, whichever is later, after the commencement' has no verb; 'is' is missing before 'after'. The meaning is clear.

*Fix:* Insert "is" before "after the commencement of the Employment Relations (Triangular Employment) Amendment Act 2019".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#LMS363801) · Lean: `NzLaw.Faults.«f_1419419aca51»`

### ERA sch 3 cl 6(4): wrongWord (low, reading)

> The power to issue a summons under this section

The provision is a clause of Schedule 3, not a section; the power to issue a summons is in this clause (cl 6(1)), as the parallel Authority provision (sch 2 cl 5(3)) correctly says, and sch 3 cl 7(3) itself refers to 'subclause (4) of that clause'.

*Fix:* Replace "this section" with "this clause".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM62203) · Lean: `NzLaw.Faults.«f_a3b37659cfc5»`

### ERAR sch 1 form 5: wrongWord (low, reading)

> I attach the following documents that I think are relevant to the problem or matter: [list all the documents that you wish to rely on or refer to in making this application and attach them to this application]. This statement in reply is lodged by

Form 5 is the controlling third party's statement in reply, not an application, but its instruction on attaching documents (copied from form 4) tells the third party to list documents relied on 'in making this application' and attach them 'to this application'. The meaning is still clear from context.

*Fix:* Replace "in making this application and attach them to this application" with "in making this statement in reply and attach them to this statement in reply".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/186/en/latest/#DLM8240) · Lean: `NzLaw.Faults.«f_361643bbfa99»`

### ERPM sch form 1: missingWord (low, reading)

> Accompanying this application are— a copy of the society's certificate of incorporation under the Incorporated Societies Act 1908 or the Incorporated Societies Act 2022; and society’s rules or constitution as registered

Paragraph (b) of the list of documents accompanying the application lacks 'a copy of the' (cf. paragraph (a) and ERA s 13(2)(b), which requires a copy of the constitution), so it reads 'are— ... and society's rules or constitution'. Possible counter-reading: the omission may be a rendering artefact of the packet, though the full text shows the same words.

*Fix:* Replace "and society’s rules or constitution" with "and a copy of the society’s rules or constitution".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/185/en/latest/#DLM7964) · Lean: `NzLaw.Faults.«f_32f6bccb677b»`

### HA s 47(a): extraWord (low, reading)

> falls on a day on which, but for it being a public holiday, would otherwise be a working day

'on which' leaves the relative clause without a subject ('a day on which ... would otherwise be a working day'); the parallel provisions (ss 48(2), 49, 56(1)(a)) say 'falls on a day that would otherwise be a working day'. Meaning is clear.

*Fix:* Replace 'on which' with 'that' ("falls on a day that, but for it being a public holiday, would otherwise be a working day").

[Official text](https://www.legislation.govt.nz/act/public/2003/129/en/latest/#DLM237124) · Lean: `NzLaw.Faults.«f_4bfb1e809d15»`

### PLEPA s 70A(1)(b): wrongWord (low, reading)

> an employee’s ordinary pay or average weekly income from work for the purpose of section 71M(1)

Section 71M(1) uses the defined term 'ordinary weekly pay' (s 71C), not 'ordinary pay', which the Act does not define. The Labour Inspector's determination is plainly meant to settle the s 71M(1) figure. A possible counter-reading is that 'ordinary pay' is a loose shorthand, but it does not match the defined term the cross-referenced provision uses.

*Fix:* Replace 'ordinary pay' with 'ordinary weekly pay'.

[Official text](https://www.legislation.govt.nz/act/public/1987/129/en/latest/#DLM121078) · Lean: `NzLaw.Faults.«f_7ec0741134bc»`

### PLEPA s 70G(1)(b): wrongWord (low, proved)

> section 71M(lA)

Section 71M has subsection (1A) and no subdivision (lA). The letter l stands where the numeral 1 is meant.

*Fix:* section 71M(1A)

[Official text](https://www.legislation.govt.nz/act/public/1987/129/en/latest/#DLM121095) · Lean: `NzLaw.Faults.«f_dffe3565a5f9»`

### PLEPA s 71ZA(3): wrongWord (low, reading)

> Clauses 2 and 3 of Schedule 6 of the Public Service Act 2020 applies

The plural subject 'Clauses 2 and 3' takes a singular verb 'applies'. This is a grammatical slip and the meaning is clear.

*Fix:* Replace 'applies' with 'apply'.

[Official text](https://www.legislation.govt.nz/act/public/1987/129/en/latest/#DLM121762) · Lean: `NzLaw.Faults.«f_799fe3779a3c»`

### PLER sch 2 form 3: wrongWord (low, reading)

> the biological mother should begin her maternity leave on that date

The Act no longer has "maternity leave"; the leave started early on a certificate is primary carer leave (s 13), and the same form elsewhere calls it primary carer leave. The meaning is clear but the term is obsolete.

*Fix:* Replace "maternity leave" with "primary carer leave".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2016/68/en/latest/#DLM6781044) · Lean: `NzLaw.Faults.«f_22c61c860b76»`

### SIWA s 96(3): wrongWord (low, reading)

> comprises screen workers to whom an existing occupational contract applies

"screen workers" is not a term the Act uses or defines; everywhere else (including s 96(2) immediately before) the defined term is "screen production workers". The meaning is clear but the wrong term is used.

*Fix:* Replace "screen workers" with "screen production workers".

[Official text](https://www.legislation.govt.nz/act/public/2022/52/en/latest/#LMS296915) · Lean: `NzLaw.Faults.«f_9bd5df50b658»`

### SIWR r 7(1): wrongWord (low, reading)

> Registrar of Screen Industry Workers

No office called the "Registrar of Screen Industry Workers" exists; the Act (s 94, and s 85 which r 7(1) cites, via the definition of Registrar) and r 3(1), r 5(3) and r 6(1) of these regulations all name the Registrar of Screen Industry Organisations, plainly the officer meant.

*Fix:* Replace "Registrar of Screen Industry Workers" with "Registrar of Screen Industry Organisations".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2022/299/en/latest/#LMS777885) · Lean: `NzLaw.Faults.«f_6445c9f196d4»`

### VEPA s 14ZE(1): wrongWord (low, proved)

> section 14Y(l)

Section 14Y has subsections (1) and (2) and no paragraph (l). The letter l stands where the numeral 1 is meant: the subsection that forbids dismissal is s 14Y(1).

*Fix:* section 14Y(1)

[Official text](https://www.legislation.govt.nz/act/public/1973/25/en/latest/#DLM410429) · Lean: `NzLaw.Faults.«f_0347bb6ca7f5»`

## Outdated: overtaken by later events

### ECR r 69(2): staleName (medium, mechanical)

> In any such case, rule 11 of the Court of Appeal (Civil) Rules 1997 applies, with all necessary modificatio

Security for costs on appeal applies 'rule 11 of the Court of Appeal (Civil) Rules 1997'; those rules were revoked and replaced by the Court of Appeal (Civil) Rules 2005, whose numbering differs.

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034835)

### ERA s 137(1)(a)(ix): staleName (medium, mechanical)

> sections 83, 83A, and 83B of the Fire Service Act 1975; or

The Authority's compliance-order power still lists breaches of ss 83, 83A and 83B of the Fire Service Act 1975, which the Fire and Emergency New Zealand Act 2017 repealed. The listed duties no longer exist under that Act.

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60387)

### ERA sch 1A: staleName (medium, mechanical)

> d catering services, orderly services, or laundry services for the health sector (being any hospital, as defined by the Hospitals Act 1957 and any hospital within the meaning of 

Schedule 1A (employees protected on restructuring) covers services for 'any hospital, as defined by the Hospitals Act 1957'; that Act is repealed, so the definition the coverage rests on is in a repealed enactment.

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM61724)

### ECR r 32: staleName (low, mechanical)

>  person who is a Maori within the meaning of Te Ture Whenua Maori Act 1993, the provisions of rules 1.16 to 1.19 of the District Courts Rules 2014 apply with all necessary modifications.

Names the District Courts Rules 2014, renamed the District Court Rules 2014 by the District Court Act 2016.

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/250/en/latest/#DLM2034787)

### ERA s 13(2)(a): staleName (low, mechanical)

> a copy of the society’s certificate of incorporation under the Incorporated Societies Act 2022 or the Incorporated Societies Act 1908; and

A society applying to register as a union may still show incorporation under the Incorporated Societies Act 1908; that Act is now repealed and societies that did not reregister under the 2022 Act have ceased, so the alternative is spent (also s 13(3) and s 14(1)(b)).

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM58634)

### ERA s 137(1)(a)(vii): staleName (low, mechanical)

> section 11(3)(c) of the Health and Disability Services Act 1993; or

The compliance-order power lists s 11(3)(c) of the Health and Disability Services Act 1993, which is repealed.

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60387)

### ERA s 150A(3)(a): staleName (low, mechanical)

> apply if the party to whom the payment is required to be made is receiving or has received legal aid under the Legal Services Act 2000 for any matter related to the employmen

The exception for parties receiving legal aid names the Legal Services Act 2000, repealed and replaced by the Legal Services Act 2011.

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM60924)

### ERA s 69OB(1) (definition of employee transfer costs information, paragraph (a)): staleName (low, reading)

> and the new employer were not an exempt employer

The term "exempt employer" is not defined or used anywhere else in the Act: the exemption of small and medium employers from subpart 1 of Part 6A was repealed (with the related s 69OC(2A), (3A), (3B), (5) and (7), shown as repealed), so the qualification names a category that no longer exists and cannot be applied.

*Fix:* Omit "and the new employer were not an exempt employer".

[Official text](https://www.legislation.govt.nz/act/public/2000/24/en/latest/#DLM59663) · Lean: `NzLaw.Faults.«f_c65e736ca358»`

### ERAR r 26(3): staleName (low, reading)

> may be filed in any District Court

Since the District Court Act 2016 there is a single District Court, and the Act itself (s 141(1)) now says 'the District Court'; 'any District Court' and 'a District Court' assume the former plural District Courts. Possible counter-reading: a general deeming provision in the District Court Act 2016 reads such references as to the District Court, so the meaning is saved, but the name is still stale.

*Fix:* Replace "any District Court" with "the District Court" and "a District Court" with "the District Court".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/186/en/latest/#DLM8236) · Lean: `NzLaw.Faults.«f_30c69b807ea4»`

### ERPM sch form 4: staleName (low, reading)

> (or, for the purposes of paragraph (6), before a District Court)

The form restates s 225(4)(b), which since the District Court Act 2016 refers to 'the District Court' (a single court); the form still speaks of 'a District Court' as if there were several. Possible counter-reading: a deeming provision in the District Court Act 2016 reads 'a District Court' as the District Court, so the meaning survives.

*Fix:* Replace "before a District Court" with "before the District Court".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2000/185/en/latest/#DLM7964) · Lean: `NzLaw.Faults.«f_ab05552a9f17»`

### MWA s 5(1): staleName (low, reading)

> The Minister of Labour shall

The annual review duty is placed on the "Minister of Labour", a portfolio that no longer exists under that name; the responsible office is now the Minister for Workplace Relations and Safety, as the current Minimum Wage Order itself records when it recites compliance with s 5(2). The section plainly means today's responsible Minister.

*Fix:* Replace "The Minister of Labour" with "The Minister" and define Minister as the Minister responsible for the administration of this Act (or name the Minister for Workplace Relations and Safety).

[Official text](https://www.legislation.govt.nz/act/public/1983/115/en/latest/#DLM74416) · Lean: `NzLaw.Faults.«f_2e85259edd10»`

### MWA s 9(b): staleName (low, mechanical)

> renticeship entered into under the Maori Housing Amendment Act 1938, the New Zealand Railways Corporation Act 1981, the Defence Act 1971, the Post Office Act 1959, or the State

The exclusion for apprentices lists indentures under the Defence Act 1971, the Post Office Act 1959 and the State Services Act 1962, all repealed decades ago.

[Official text](https://www.legislation.govt.nz/act/public/1983/115/en/latest/#DLM74442)

### PLEPA s 76(2): expired (low, mechanical)

> section 18

Section 76(2) is a transitional rule for children taken into care before 1 January 1988 and limits ss 8, 18 and 24; ss 18 and 24 are repealed and the leave it governs could only have been taken decades ago. The subsection is spent but still printed as live.

*Fix:* repeal s 76(2)

[Official text](https://www.legislation.govt.nz/act/public/1987/129/en/latest/#DLM121793) · Lean: `NzLaw.Faults.«f_adcb3605d72e»`

### PLER r 10(3)(b): staleName (low, reading)

> the custody of the chief executive of the Ministry of Social Development

Same as r 6(2)(b): since 1 April 2017 custody orders under the Oranga Tamariki Act 1989 place children in the custody of the chief executive of Oranga Tamariki—Ministry for Children, so the evidence letter cannot come from the chief executive of the Ministry of Social Development as named.

*Fix:* Replace "chief executive of the Ministry of Social Development" with "chief executive of Oranga Tamariki—Ministry for Children" (and "that Ministry" accordingly).

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2016/68/en/latest/#DLM6781025) · Lean: `NzLaw.Faults.«f_065e4a9ffb1c»`

### PLER r 6(2)(b): staleName (low, reading)

> the custody of the chief executive of the Ministry of Social Development

Custody orders under the Oranga Tamariki Act 1989 vest a child in the custody of the chief executive of the department administering that Act, which since 1 April 2017 is Oranga Tamariki—Ministry for Children, not the Ministry of Social Development. The Act name was updated but the chief executive was not, so the provision names an office that no longer holds that custody.

*Fix:* Replace "chief executive of the Ministry of Social Development" with "chief executive of Oranga Tamariki—Ministry for Children" (and "that Ministry" accordingly).

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2016/68/en/latest/#DLM6781020) · Lean: `NzLaw.Faults.«f_4a37397f1192»`

### PLER sch 2 form 1: staleName (low, reading)

> a letter from the chief executive of the Ministry of Social Development

Form 1's lead-in repeats the stale office: the chief executive who holds custody under the Oranga Tamariki Act 1989 is, since 1 April 2017, the chief executive of Oranga Tamariki—Ministry for Children.

*Fix:* Replace "Ministry of Social Development" with "Oranga Tamariki—Ministry for Children".

[Official text](https://www.legislation.govt.nz/secondary-legislation/pco-drafted/2016/68/en/latest/#DLM6781044) · Lean: `NzLaw.Faults.«f_735c264c6fbc»`

### SIWA s 82(2)(a): staleName (low, mechanical)

> a copy of the society’s certificate of incorporation under the Incorporated Societies Act 1908 or the Incorporated Societies Act 2022;

As ERA s 13: registration as a worker organisation still accepts incorporation under the repealed Incorporated Societies Act 1908.

[Official text](https://www.legislation.govt.nz/act/public/2022/52/en/latest/#LMS566245)

### WPA s 18(1): staleName (low, reading)

> This Act shall be administered in the Department of Labour.

The Department of Labour was disestablished in 2012 and its functions moved to the Ministry of Business, Innovation, and Employment; the section names as current a department that no longer exists. Other employment Acts (e.g. PLEPA s 2, ERA) use the generic "the department ... for the time being responsible for the administration of this Act".

*Fix:* Replace "the Department of Labour" with "the Ministry of Business, Innovation, and Employment" (or repeal s 18 and rely on the generic administering-department formula).

[Official text](https://www.legislation.govt.nz/act/public/1983/143/en/latest/#DLM74866) · Lean: `NzLaw.Faults.«f_1063cbb5e893»`

### WPA s 2 (definition of financial institution): staleName (low, reading)

> includes the Post Office Savings Bank

The Post Office Savings Bank ceased to exist in 1987 when its business passed to Post Office Bank Ltd (PostBank, later absorbed by ANZ); the definition names it as a current institution. Possible counter-reading: the words are merely a harmless historical inclusion, but they are worded as live and refer to no existing body.

*Fix:* Omit "the Post Office Savings Bank and".

[Official text](https://www.legislation.govt.nz/act/public/1983/143/en/latest/#DLM74816) · Lean: `NzLaw.Faults.«f_bfe73209733c»`

## Markup errors in the official XML

The words are right but the link behind them is wrong. These are publishing errors, not faults in the law.

- **ERA s 82AA, definition of “specified pay deduction”(b)(i)**: “section 95C(1) and (2)”: The words cite the in-force s 95C (inserted 2025), which has subsections (1)-(3); the official link points at the earlier s 95C ('Notice of specified pay deduction', repealed 2018). The law reads correctly; the hyperlink on legislation.govt.nz goes to the wrong version.
- **ERA s 82AA, definition of “specified pay deduction”(b)(ii)**: “section 95C(3)”: The words cite the in-force s 95C (inserted 2025), which has subsections (1)-(3); the official link points at the earlier s 95C ('Notice of specified pay deduction', repealed 2018). The law reads correctly; the hyperlink on legislation.govt.nz goes to the wrong version.
- **ERA s 95F(1)(b)**: “section 95C(1) and (2)”: The words cite the in-force s 95C (inserted 2025), which has subsections (1)-(3); the official link points at the earlier s 95C ('Notice of specified pay deduction', repealed 2018). The law reads correctly; the hyperlink on legislation.govt.nz goes to the wrong version.
- **ERA sch 1AA cl 2(4)**: “sections 22 to 30”: The words 'sections 22 to 30' name sections of the 2014 amendment Act, and the same words in paras (a) and (b) are marked as external links; here the link is marked internal (intref) to an id the Act does not have, so it leads nowhere.

## Reports rejected on second reading

Listed for transparency; none is counted.

- **EPA s 13Q(1)(b)** (gap): A favourable s 13PB(2) decision requires no notice, so an employer who gives no s 13PB(4) notice is, on the scheme, one whose claim proceeds to the merit decision and the s 13Q(4) deeming; reasonable lawyers would read s 13Q as reaching that employer rather than letting it profit from its own breach of the mandatory duties in ss 13PA(1)-(2) and 13PB(1)-(2), which are in any event separately enforceable. This is an interpretive point, not a defect in the words.
- **ERA s 14(1)(b)** (staleName): The words are in the text, but the 1908 Act alternative is at most a spent limb that does no harm: the operative 2022 Act limb works, nobody is misled about who qualifies, and the wording deliberately mirrors s 13(2)(a) and s 13(3) (and the prescribed form), which still need the 1908 reference for unions registered on 1908 Act rules. The repeal and end of the transition period are not shown in the official text supplied, so the claim cannot be confirmed from it, and a harmless transitional alternative is a tidy-up point rather than a defect.
- **ERA s 69OEA(5)** (extraWord): "The information details" reads as a compound noun (details of the information) followed by "specifying" (a) and (b). It is awkward but works on its words, and the duty is unambiguous. It is a style point, not a defect in the law.
- **ERA s 74(1)** (gap): The words appear in the table, but the bands are naturally read as a continuous scale (a total of 5.5 sits within the step from the first band to the second, and so on), and the table itself contemplates fractional totals with 'or part of that number'. How a half-count total maps to a band is a matter of interpretation on which the text works, not a defect that leaves the rule unworkable.
- **ERA s 142Q(1)** (missingWord): The words are in the text, but this is at most a loose participle whose meaning is plain: read with s 142M(1), the Registrar's duty arises once the court has made the banning order, and no reader could think the Registrar has power to make one. That is a style point, not a defect in the law.
- **ERA s 184(1A)(c)** (impossibleRule): Paragraph (c) speaks of "the challenge", which refers back to the challenge in paragraph (b); where no challenge is applicable there is no such challenge and (c) naturally falls away with (b). Read together the conditions are workable, so this is at most a matter of interpretation, not a defect.
- **ERA s 231** (gap): The operative words authorise entry to 'that dwellinghouse or any part of that dwellinghouse that is ... a place where any person is employed'; the relative clause qualifies only 'any part', so a warrant issued on the paragraph (b) ground can still authorise entry to the dwellinghouse itself. The narrower tail limits only the alternative of a part-only warrant, so the text works for s 229A cases and the point is at most a drafting infelicity.
- **ERA sch 1AA cl 14(4)** (gap): Read in context, subclause (4) is a bridging rule for the subclause (2) case: both its terminating events are steps under subclause (2), and subclause (3) separately gives employees without an exemption actual rest and meal breaks from commencement, which displaces compensatory measures that exist only in lieu of breaks. Reasonable lawyers would confine (4) to subclause (2) employees, so the text works.
- **HA s 8(2)** (figureSlip): The words are in the official text (the source XML gives variable c simply as 'is 4.'), so this is the formula as enacted, not a slip. A fixed divisor of 4 for the fallback calculation is a deliberate simplification that, for the usual monthly pay period, errs slightly in the employee's favour under minimum-entitlement legislation; changing it is a policy question, not a defect in the words.
- **PLEPA s 26(6)** (wrongReference): Section 26(6) is about the number of hours worked, and s 71DB(2) is the provision that fixes the preterm-baby hours as additional permitted hours, so hours worked 'in accordance with' it is a workable reading. The s 2 definition of keeping-in-touch day already brings in s 71DB(1), so nothing is lost and the meaning is not in doubt. This is a matter of drafting choice, not a defect I would defend.
- **SIWA s 34(4)(a)** (wrongReference): Read with s 32(3)(a), which requires every contract to state an expiry date or event that complies with s 34(1), 'the date calculated under subsection (1)(b)' naturally means the contract's own expiry date, fixed within the 6-year limit set by (1)(b), not a separate 6-year maximum date. The wording is loose, but on that reading s 34(4) works as intended (the later of the contract's expiry and the date the application is declined), so this is a matter of interpretation, not a confirmed defect.

## Compared with Lexifina's US results

Same pipeline shape and taxonomy, so counts are comparable in kind but not in scale: this corpus is 1,459 units in force, a small fraction of the US Code. As in the US work, wording slips and stale names dominate and true logic faults are few, the reference layer is where proof does most of its work, and most first-reading reports that fail do so on a saving reading. Two things are specific to NZ: repealed provisions keep their numbers and reinserted ones can share a designation with them (ERA ss 95A to 95G), which the structure layer has to model; and the PCO XML carries links for most references, so link-versus-words disagreements are a check of their own.

## Caveats

- **Readings are model judgements.** Two independent readings and a review make false positives less likely, but there is no measured false-positive rate, and recall is unknown. A lawyer should check any fault before it is relied on or reported to PCO.
- **Not checked against case law or legislative history.** A court may already read some of these as working.
- **References to other enactments** (374) are parsed but not resolved; the title screen only checks whether a named Act is still in force.
- **No rules layer.** The Lean model covers structure and references; the norms themselves are not formalised, so logic faults rest on reading, not proof.
- **Versions.** Each instrument is the latest consolidation at the date shown; amendments not yet consolidated are not reflected.
