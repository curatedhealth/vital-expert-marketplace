---
name: launch-navigator-capability-map
description: Use first for any launch governance question, or when unsure which launch skill applies. Shows the five missions in Portfolio & Launch Excellence, their steps, which job skill to use when, and which skills are built. Not for doing the work itself.
metadata: { level: CF02 map, register_code: CF-04.01.09, version: 0.2.0, release_state: Draft }
---

# Portfolio & Launch Excellence: missions and register

Build state: every skill below is **built (Draft)**: a kit exists in this plugin. **code pending** = the register row for the skill's CF04 code does not exist yet (a pending migration creates it); the skill is usable now. Check a skill folder before promising anything.

## Mission: Launch Readiness (CF-04.01.09.4): are we ready to proceed?
| Step | Job skill (CF04) | State | Use when | Who |
|---|---|---|---|---|
| 0 | design-gate-framework (.4.8) | built (Draft) | before the first gate is scheduled | agent drafts; team sets bars; sponsor ratifies |
| 1 | design-readiness-scorecard (.4.2) | built (Draft) | before the first readiness review | agent with review |
| 2 | assess-launch-readiness (.4.1) | built (Draft) | each readiness checkpoint | owners score; agent collects |
| 3 | close-readiness-gaps (.4.3) | built (Draft) | a dimension is below the team's bar | agent with review |
| 4 | Companion premortem | reused | before a gate decision | human only |
| 5 | run-red-team-review | built (Draft) | at the gates the team lists | human only |
| 6 | run-gate-review | built (Draft) | each gate | session human only; pack agent |
| 7 | prepare-go-no-go | built (Draft) | the launch decision; any market hold | human only |
| 8 | record-launch-decision | built (Draft) | end of every decision | agent drafts; two signers prepared |

## Mission: Launch Strategy (CF-04.01.09.1): where to play, how to win
build-launch-scenarios (.1.1, built (Draft)); classify-launch-archetype, build-value-driver-tree, build-assumption-register, anchor-forecast-to-reference-class (built (Draft)).

## Mission: Portfolio Optimization (CF-04.01.09.3): what to launch where, in what order
sequence-indications (.3.2), plan-lifecycle-and-loe (.3.1), monitor-lifecycle-triggers (.3.3): built (Draft). rank-portfolio-options, sequence-launch-countries, build-wave-plan: built (Draft).

## Mission: Launch Performance (CF-04.01.09.2): what is happening, what to change
track-launch-performance (.2.1), benchmark-launch-curve (.2.2), classify-launch-trajectory (.2.3), run-launch-retrospective (moved from .1.3; includes pattern curation and next-launch seed): built (Draft). design-control-tower, define-signal-rules, decide-course-correction: built (Draft).

## Mission: Launch Operating Model & Resourcing (CF-04.01.09.5)
design-launch-organization (moved from .1.2) and set-decision-rights (.5.2): built (Draft). plan-governance-forums, plan-war-room, plan-launch-budget-and-capacity, choose-launch-excellence-model: built (Draft). Excludes field force sizing, territory design and MSL deployment.

## Code pending
These skills carry a CF04 code whose register row does not exist yet: run-gate-review (.4.4), run-red-team-review (.4.5), prepare-go-no-go (.4.6), record-launch-decision (.4.7), build-value-driver-tree (.1.4), build-assumption-register (.1.5), classify-launch-archetype (.1.6), anchor-forecast-to-reference-class (.1.7), design-control-tower (.2.4), define-signal-rules (.2.5), decide-course-correction (.2.6), sequence-launch-countries (.3.4), build-wave-plan (.3.5), rank-portfolio-options (.3.6).

## Relations
- run-gate-review REQUIRES design-gate-framework and a named launch decider (set-decision-rights, design-launch-organization).
- assess-launch-readiness REQUIRES design-readiness-scorecard.
- record-launch-decision CAN FOLLOW every skill; it is the last step of any decision.
- Strategy gate content comes from build-value-driver-tree and build-assumption-register when the team has built them; otherwise run-gate-review runs with the team's own pack list.
- Operating Model skills are first-wave because the launch lead and decision rights are due by the first gate (LEX; design package CT-5).

## Routing to function plugins
Regulatory pathway, reference-pricing analysis, valuation, competitive landscape and HTA order are inputs from function plugins. If a function plugin is not installed, say so and name the input contract (design package 05 §0). The routing data file is not populated (owner decision).
