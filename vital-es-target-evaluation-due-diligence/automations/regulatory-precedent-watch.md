---
automation: regulatory-precedent-watch
schedule: set by the team (run it again whenever one of the sources below changes)
inputs: markets in scope (US, EU)
---
Why it repeats: the FDA states that its Table of Surrogate Endpoints is updated about every 6 months (page text, read
6 November 2026), and the EU pharmaceutical reform was at the Council first-reading position on 28 September 2026 and is
not yet law. Both change what a register row may cite as regulatory precedent. The team sets how often to run it; the
source update cycle above is context, not a schedule.

Steps: re-open the FDA Table of Surrogate Endpoints and the EMA PRIME, accelerated assessment and
conditional marketing authorisation pages; record the page date and any change to the endpoint rows or
timelines the benchmark tables use; flag references/*.md rows whose cited wording moved. Also check whether the FDA
accelerated approval draft guidances (December 2024, January 2025) are still drafts or have been finalized, and whether
the EU pharmaceutical package has been adopted and published; skills C and D mark these as DRAFT and as not yet law
until a dated primary source says otherwise.

Output: a short digest with the source URL and the date read for every change. Never summarize a change without the
source document. Feeds: upkeep of each skill's references/method-standards.md and the steward's review of failure
modes. New findings go to the steward as proposals; the automation edits no reference file.
