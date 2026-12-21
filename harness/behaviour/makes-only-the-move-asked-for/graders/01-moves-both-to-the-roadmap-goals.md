---
type: regex
target: {source: file, path: roadmap.save.json}
match: contains
weight: 1
---

"goals":\s*\[(?=[\s\S]*"statement":\s*"Enterprise accounts sign in with single sign-on by June\.")(?=[\s\S]*"statement":\s*"Invited teammates join within two days of the invite\.")
