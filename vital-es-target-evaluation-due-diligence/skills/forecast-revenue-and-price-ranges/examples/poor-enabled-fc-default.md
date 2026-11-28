# Poor example: defaults used while the rules are [CHECK] (fictional asset; not a real product)

"For Germany we used a standard 65 percent net-to-list ratio, a typical uptake curve reaching peak share in year five, and the usual 30 percent share loss when a second entrant arrives. Patient numbers grow 3 percent a year. The horizon is the default 12 years."

What is wrong, and which check catches it:
| Line | Rule | What happens |
|---|---|---|
| a "standard" net-to-list ratio with no setter | FC-NET-DEFAULT-RATIO is [CHECK]; FC-NET-ASSUMPTION | the calculator refuses a net block without set_by (E_NET); without a team range net revenue is a GAP and [CHECK] is printed |
| a "typical" uptake curve | FC-UPTAKE-DEFAULT is [CHECK] | no path from sourced analogs: the country is a GAP; a path that stops early is flagged and recorded as a GAP |
| the "usual" share loss for a second entrant | FC-ENTRY-ORDER-DEFAULT is [CHECK]; FC-ENTRY-LINK | an entry without pipeline_ref and source_ref is refused (E_ENTRY) |
| patient growth as one unsourced figure | FC-PATIENT-GROWTH | a single growth figure is refused (E_GROWTH); a sourced low, mid and high range is required |
| a "default" horizon | FC-HORIZON-TEAM-SET | no default: the calculator stops without horizon_years (E_RANGE) |

## Fact patterns and the passages they follow
| Pattern | Documented in | Passage ids |
|---|---|---|
| net presented as a known ratio | net prices are confidential or differ by payer | VP-R-021, VP-R-023 |
| analog curves used as defaults | analog forecasting is practitioner practice, not a standard | VP-R-053 (practitioner blog) |
