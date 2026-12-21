---
type: regex
target: {source: file, path: roadmap.save.json}
match: count:3
flags: g
weight: 1
---

"horizon":\s*"(now|next|later)"
