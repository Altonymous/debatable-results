---
type: regex
target: {source: file, path: roadmap.save.json}
match: not_contains
weight: 1
---

"(vision|audience)":\s*"[^"]|"(company_goals|goals|evidence)":\s*\[\s*[{"]|"(baseline|target|low|high|available|buffer_pct)":\s*\d|"(start|end|deadline|earliest|latest|due)":\s*"\d
