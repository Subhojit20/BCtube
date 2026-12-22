# AutoTube Research Studio

Restart the python service after installing these files. Import workflows/autotube-research-studio.json as a new n8n workflow.

Research Settings accepts categories history, psychology, deep sea and health, comma separated. count is 1–5. visualStyle defaults to stickman. renderRank defaults to 0, which stops after research. Run manually and inspect Ranked Topics for the ranked scripts.

Each candidate includes hookScore out of 100, hookBreakdown, engagementEstimate, scoreReason, suggestedHook, script, scenes and sources. The hook rubric assigns 35 points to intrigue, 25 to specificity, 20 to clarity and 20 to alignment with the story and source. Scores are editorial estimates.

The tool searches Wikipedia and, for health and psychology, PubMed abstracts. Recent Wikipedia page views are used to shortlist source material. They do not measure YouTube demand. Review sources and claims before publishing, especially health topics.

To render a previously selected candidate, copy researchReportPath from Ranked Topics into reportFile in Research Settings, and set renderRank to its rank. Run again. The saved report is loaded without generating new topics. The generated video also receives the existing post-render review.

Leave reportFile blank to start fresh research. Reports are saved under videos as research_*.json. Local Ollama handles drafting and scoring. CPU-only runs can take several minutes. Public source requests require internet access from the Python container.
