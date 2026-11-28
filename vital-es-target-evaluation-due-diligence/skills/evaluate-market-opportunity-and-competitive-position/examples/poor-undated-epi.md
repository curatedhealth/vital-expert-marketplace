# Poor example: undated epidemiology (fictional; not a real product)

"FX-801 addresses 2.1 million patients."

What is wrong, and which check catches it:
| Line | Rule | What happens |
|---|---|---|
| no source, no year, no geography | skill rule 1; PREVALENCE-REPORTING (VP-G-010, VP-G-013; GATHER VP-G-001) | market_check.py records that market as a GAP (E_SOURCE, E_YEAR or E_GEO for a missing field) and continues with the other markets; validate_register.py returns E_POP_FIELDS |
| no measure (complete or partial prevalence, incidence) | PREVALENCE-REPORTING (VP-G-010) | recorded as a GAP: the measure is not stated |
| one number, no low, central and high | skill output contract | the addressable figure is a range from sourced shares; a single figure with no shares is the prevalent population, not the addressable one (GAP) |

Refuse: every population row needs source, year and geography, or it is a [GAP] with the consequence stated.
