# Exclusivity register: {asset} ({buyer_mode}, {unit}, markets {markets} [C-R6])

Scope: a patent and exclusivity landscape (dates, periods, ownership and license chain, disputes, questions for counsel). It is not a freedom-to-operate report: a freedom-to-operate report is a request for a legal opinion on infringement (VP-C-101), which only counsel gives [C-R1, C-R7].
Reviewer: {name, date [C-GOV9], or UNSIGNED [C-GOV9]}    FTO opinion: HUMAN ONLY [C-GOV1] (counsel: {name} [input]; request status: {from the inputs, else [GAP]} [C-R14])    Status: Draft    Documents read as of: {as_of_date [input: as_of_date], or [GAP]}
Structure: decision-ready order [C-ENG7]. Machine-read twin: register.json, checked against the register schema; this markdown is checked for unsourced statements [C-ENG6].

How to write every line [C-R10, C-R11, C-R19]:
- Each date carries its own rule, passage or input id beside it: [US-PTE-CAP-14Y], [VP-C-...], [input: field]. A bare skill rule such as [C-R5] shared by several dates is not enough. Each period, clock, day count ("60-day", "45 days", "six months"), statute section ("156(a)", "262(m)(2)", "Art 8(2)") and threshold carries an id too [C-R10].
- This holds everywhere: headings, every table cell (or the column header), the gap table, options, ranking stability, the BD or investor view, questions, the company roll-up and the answer-first lines.
- Cite the id, never a file name. Engineering rules and governance gates have ids (C-ENGn, C-GOVn); a decider is named only as its C-GOV gate states.
- A value marked [CHECK] or [GAP], or a disabled rule, is never used to compute, bound or describe another date, even as context or "not adopted"; write what it blocks.
- Whether something has ended, closed or passed is said only against the as-of date above [C-R19]; with none, give the end date and write that its status is a [GAP]. Never use the run date.
- State a legal consequence only from a registered passage, quoted no further than the registered text; otherwise ask counsel [C-R13]. Absence is a [GAP] with its consequence, never a status word for not known [C-R10].
- "First", "then", "earliest", "latest" only after sorting the dates [C-R22].

## Answer first (three lines)
1. This is a landscape, not a freedom-to-operate report [C-R7]. Effective exclusivity date, US: all patents {date} [rule ids]; composition only {date} [rule ids] (without indication-limited periods: {date}; {date} [rule ids]). EU: all patents {date}; composition only {date} (without: {date}; {date}) [rule ids]. Which patents and periods count: a person decides [C-R5, C-R8].
2. The open questions for counsel that matter most, and what each puts at risk.
3. Disabled rules ([CHECK]), CONDITIONAL extensions and GAPs that change a date, each with what it blocks [C-R11].

## Register
### Patent families
| Family | Patent | Jurisdiction | Claim types | Expiry (supplied, or computed from filing date [US-TERM-20Y / US-TERM-URAA / EP-TERM-20Y]) | PTA days / terminal disclaimer [US-PTA-IN-BASE, US-TD-LIMIT] | Base expiry [rule id] | Extension (rule id; 156(a) status; CONDITIONAL if pta_days is [GAP]) | Final expiry [rule ids] | Source |
|---|---|---|---|---|---|---|---|---|---|
A supplied expiry that differs from the computed statutory term is shown as [CHECK] beside it [C-R9].

### Patent term extension: one patent per review period [US-PTE-ONE-PATENT, C-R4]
| US patent | Named for extension? | 60-day window: first day; last day (approval = day 1); last day (counted after approval) [US-PTE-DEADLINE-60D, C-ENG1] | Application date [input] | Window status as of {as_of_date} [C-R19] (filed inside / late / OPEN / CLOSED / [GAP]) | Consequence [VP-C-015] | Extension if this patent were the one extended (ALTERNATIVE only; binding cap) [rule ids] |
|---|---|---|---|---|---|---|
Consequence column: for a patent with no application recorded, write in the words of VP-C-015: "such an application may only be submitted within the sixty-day period beginning on" the approval date; with no application inside it, no extension is available for this patent on this approval [US-PTE-DEADLINE-60D]. The choice of patent is listed under decisions needed [C-R4, C-GOV4].

### Regulatory review period phases [US-PTE-PHASES, VP-C-016]
| Patent | Testing phase (from; to; days) [input dates] | Approval phase (from; to; days) [input dates] | After issue [US-PTE-AFTER-ISSUE] | Diligence reduction [US-PTE-DILIGENCE, VP-C-011] | Days counted [US-PTE-TESTING-HALF, US-PTE-APPROVAL-PHASE-FULL] | Caps [US-PTE-CAP-5Y, US-PTE-CAP-14Y] |
|---|---|---|---|---|---|---|
Show each phase whose dates are given, even when another input blocks the extension [C-R21]. Issued after enactment: read off the issue date [US-PTE-ENACTMENT, VP-C-219]. No due-diligence petition filed [input]: reduction zero on the inputs [VP-C-011, VP-C-220].

### Regulatory exclusivities
| Market | Period [rule id] | Scope (asset / indication) | Start [input] | Base end [base rule id] | Additions (rule id, length) | End with additions [rule ids] | Status as of {as_of_date} [C-R19] | Source id |
|---|---|---|---|---|---|---|---|---|
Each addition applies only to the periods its passage names [C-R15]. An EU orphan period reduced to six years states the VP-C-081 condition [EU-ORPHAN-6Y, C-R21].

### Ownership and license chain
| Family | Owner of record | Chain (document, date) | Upstream licensor | Obligations passing to a buyer (type, trigger) | Source |
|---|---|---|---|---|---|

### Disputes and challenges
| Id | Forum | Patent | Status (as of date read) [C-R19] | Statutory window (rule id) | Statutory consequence (passage id) [C-R16] | Source |
|---|---|---|---|---|---|---|
EP opposition: the end of the nine months from the mention of grant [EP-OPP-9M, VP-C-180], the filing date and whether it falls inside; grounds as supplied [VP-C-181]; no outcome.
Paragraph IV: notice received, 45-day suit window, 30-month period end when suit was brought in time (US-PIV-30M-STAY). With no action within 45 days, or an action brought later: "the approval shall be made effective immediately" for that certification and no 30-month period applies (VP-C-205). BPCIA: exchange steps and the earliest first marketing after notice (US-BPCIA-EXCHANGE); a biosimilar application's submission date is compared with the filing bar only when the inputs give it [C-R2]. No outcome is predicted.

### Third-party search scope for counsel
Features: ...  Jurisdictions: ...  Claim types: ...  Cut-off date: ...  Known third-party families (supplied by): ...  Results returned by counsel (family, counsel reference): ...

### Failure-mode screen
| Mode | State | Register ref or reason | Gap |
|---|---|---|---|
Every mode in references/failure-modes.md (IP-01 to IP-09).

### Gaps
| Id | Missing | Why it matters (which date or period it blocks, with that date's or period's rule id) |
|---|---|---|
A view that leaves out a [GAP] patent is INCOMPLETE and names the patent [C-R20].

### Questions for counsel
1. ...
Write a question, never an answer, for any legal consequence no registered passage states [C-R13].

### Company unit only: roll-up
| Asset | US all patents [rule ids] | US composition only [rule ids] | EU all patents [rule ids] | EU composition only [rule ids] | Open items that move a date [ids] |
|---|---|---|---|---|---|
One register per asset; dates are never merged across assets. Every date keeps its rule ids here too [C-R10].

## Options to close each gap (effort, risk)
| Gap | Option | Effort | Risk (any date named carries its id) | Recommended |
|---|---|---|---|---|
Recommended is always "no": options only.

## Ranking stability
Whether the effective date changes when the all-patents and composition-only choice flips, when indication-limited periods are left out, when a CONDITIONAL extension fails, when another patent is chosen for extension, or when any one GAP input (PTA [US-PTA-IN-BASE], 156(a) condition [US-PTE-ELIGIBILITY], SPC reference date [EU-SPC-DURATION]) resolves. Name what moves; each date named carries its own rule id (not one shared skill rule); never put a date on a [GAP] or [CHECK] input [C-R10, C-R11, C-R12].

## Decisions needed and who decides
| Decision | Deciding role [gate id] |
|---|---|
| Which patents and periods count toward the effective date | named IP reviewer with the BD head or investment lead [C-GOV2] |
| Which US patent is extended for this regulatory review period [US-PTE-ONE-PATENT, C-R4] | patent counsel (named) with the owner [C-GOV4] |
| Freedom-to-operate opinion | patent counsel (named) [C-GOV1] |

## Open items
[CHECK]: ...  [GAP]: ...
BD view (deal terms) or investor view (runway to the first loss of exclusivity): every date with its own id; dates in sorted order [C-R10, C-R22].
Register checks: JSON register and markdown check exit 0 [C-ENG6].
Next skills and what each needs from this register [C-R17]: evaluate-regulatory-pathway-and-legal-risk (input: this exclusivity register: effective dates, regulatory periods, disputes and challenges); determine-commercial-viability (input: both effective-date views per market).
