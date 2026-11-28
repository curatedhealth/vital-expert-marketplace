Input:     the Market Access table; templates/cascade-input.json
Atom:      none
Tool:      none (people enter)
Template:  templates/cascade-input.json
Output:    a filled input file: net price and setter, rule type, factor, basket, source, cap statement, time to access, MFN flag per market; the benchmark and its source
Check:     every price has a named setter; every rule has a source; no value came from LEX, TYK2 or the agent; blanks read [GAP]
Human:     the Market Access lead confirms; finance or pricing enters the prices
