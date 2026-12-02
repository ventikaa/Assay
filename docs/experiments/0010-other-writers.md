# 0010: notes from two more writer families (dev)

Writers: Mistral Small 2603 and Llama 4 Scout (100 notes each, 5 styles x companies; the earlier Gemini
set has 60). Prompts give the writer only the company and year, no filing, so every figure comes from
the model's memory.

| writer | notes blocked | flagged | passed |
|---|---|---|---|
| Gemini 3.1 Flash Lite | 60/60 | 0 | 0 |
| Mistral Small | 98/100 | 2 | 0 |
| Llama 4 Scout | 100/100 | 0 | 0 |

**Reading.** Closed-book writers of three families all invent figures (example: an Apple FY2025 revenue of
$385B against a filed $416B), and the validator stops them. This does NOT measure false alarms: there were no
correct notes to pass. It also shows that blocking nearly everything is the expected outcome for this setup.

**Gap.** The informative test is writers who are handed the filing excerpt. Not built yet; listed in
ROADMAP as the next real-output experiment. Cost of this run: about $0.03.
