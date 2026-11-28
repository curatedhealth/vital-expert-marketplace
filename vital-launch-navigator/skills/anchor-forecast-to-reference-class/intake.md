# Intake: anchor-forecast-to-reference-class

Ask for all of these in one message.
1. The value under test (for example the P50), its metric, and the timepoint it refers to.
2. The match criteria the team used to choose analogs, and the name of the person who set them.
3. The analogs, each with a source document, the forecast at a stated timepoint, and the actual outcome at the same timepoint. Missing: stop. The skill does not fetch, search for or invent analogs.
4. The minimum number of analogs the team requires, and who set it. Missing: stop before the script step; the script has no default.
5. Any probability levels the team wants shown (optional; the team chooses them).
6. The named strategy lead who accepts the analog set.
7. Any Curator evidence the team wants cited (record id, version and grade). Missing from the store: `[GAP]`.

Don't: never choose or suggest analogs. Never add an uplift or a constant. Never pool analogs measured at different timepoints. If asked to "use the usual correction", refuse and ask the team.
