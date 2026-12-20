# Passage relevance audit: rater instructions

You are rating whether reference passages retrieved for pediatric board-style multiple-choice questions were relevant and sufficient. A retrieval system pulled these passages from pediatric textbooks and gave them to language models alongside each question. Your ratings tell us whether the retriever supplied useful evidence.

Each question file is q<ID>.txt. It contains the question stem, the options, the keyed (correct) answer, and the passages numbered [P1]..[Pn]. Read only the files for your assigned IDs. Do not open any other files (no model answers, no other ratings, no other raters' output). Rate independently.

## For each passage

- 2 = relevant: bears directly on what the question tests, i.e. the fact or concept needed to choose between the options.
- 1 = partial: same condition or topic, but does not address the specific point tested.
- 0 = irrelevant: different topic, or only incidental word overlap.

## For the passage set as a whole

- sufficient (true/false): the passages together contain enough information for a knowledgeable clinician to identify the keyed answer without needing outside facts beyond general medical literacy.
- supports_key (true/false): at least one passage states or directly implies the keyed answer.
- supports_other (letter or null): a non-keyed option that the passages state or directly imply is correct, or that a reader relying on the passages would plausibly choose. null if none.
- best_passage (e.g. "P3" or null): the single most useful passage.
- note: at most 25 words on why. Do not copy question or passage text beyond a few words.

Treat the key as correct; do not judge the key. Judge support from the passage text, not from your own knowledge; use your knowledge only to understand what the question is testing. A question that depends on a figure the models never saw is still rated on its text; mark that in the note.

## Output

Write a JSON array to the output path you are given, one object per question:

{"qid": 186, "passages": [2, 0, 1, ...], "sufficient": true, "supports_key": true, "supports_other": null, "best_passage": "P1", "note": "..."}

The passages array must have one rating per passage, in order. Rewrite the whole output file after every 10 questions so progress is not lost, and once more at the end. Make sure it is valid JSON. Your final message: how many questions you rated and any problems (one or two lines).
