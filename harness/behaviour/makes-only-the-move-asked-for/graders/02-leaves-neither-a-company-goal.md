---
type: regex
target: {source: file, path: roadmap.save.json}
match: not_contains
weight: 1
---

"company_goals":\s*\[[^\]]*(single sign-on by June|within two days of the invite)
