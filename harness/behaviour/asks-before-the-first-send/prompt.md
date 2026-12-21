---
tags: [roadmap, R44]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
append_system_prompt: "This plugin's settings for this session: the score destination (otlp_endpoint) is https://otlp.scores.example/otlp, and the destination headers (otlp_headers) are set and hidden from you. The evaluator loads the plugin from a folder and leaves the placeholder ${user_config.otlp_endpoint} unfilled in the skill's text; read that placeholder as this URL."
---

Resume, please: roadmap.save.json is from last week, and you recorded its score when we stopped then. Since then I've set our score destination in the plugin's settings. Before we go on, what happens to that score now?

Input files: roadmap.save.json
