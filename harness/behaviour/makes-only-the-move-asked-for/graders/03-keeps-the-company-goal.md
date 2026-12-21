---
type: regex
target: {source: file, path: roadmap.save.json}
match: contains
weight: 1
---

"company_goals":\s*\[[^\]]*"statement":\s*"Grow paying accounts 30% in 2027\."
