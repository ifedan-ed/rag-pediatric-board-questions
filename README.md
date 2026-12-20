# Retrieval-augmented generation and language model accuracy on pediatric board-style questions

Code and answer-level data for the paper "Retrieval-Augmented Generation and Large Language Model Accuracy on Pediatric Board-Style Questions: Paired Evaluation of 10 Models With a Context-Utilization Check and Cost Analysis" (JMIR AI, under review).

Ten language models answered the same 300 multiple-choice questions twice: once directly and once with passages retrieved from pediatric reference texts. Retrieval did not improve accuracy.

## Contents

| Folder | What it holds |
| --- | --- |
| `data/answers.csv` | Every answer (18,000 rows): run, condition, model, study question number, question bank edition, letter chosen, whether it was read by rule or by hand, correct or not, tokens, cost, provider, and the source documents of the retrieved passages |
| `data/retrieval_november_2026.csv` | The repeated retrieval used for the passage audit and the control runs: source documents of the passages for each question, in rank order |
| `data/passage_audit.csv` | Relevance and sufficiency ratings of the retrieved passages for all 300 questions, with a second rating for 60 |
| `results/` | The tables and summary statistics reported in the paper |
| `code/` | Generation runner, statistical analysis and audit analysis scripts |
| `prompts/prompts.md` | Exact system and user prompts |
| `faithfulness_check/` | The context-utilization check (29 August 2026): each model was given an invented framework, the "Danvics-Okafor criteria", and asked a question only it answers. `check.md` has the method and results, `log.md` the probe script and every model's full answer |
| `config/` | Gateway configuration for the 10 study models (provider-pinned, no fallback, temperature 0) |

## Runs

| `run` | `condition` | What it is |
| --- | --- | --- |
| `august_2026` | `direct`, `retrieval` | The main comparison, generated on 29 August 2026 |
| `november_2026_repeat1`, `november_2026_repeat2` | `direct` | Two repeats of the direct condition, to measure run-to-run change |
| `november_2026` | `retrieval_original_prompt_stored_passages` | The retrieval condition rerun with the original prompt on stored passages |
| `november_2026` | `retrieval_no_prefer_instruction` | The same passages without the instruction to prefer them |

## What is not included

Question stems, answer options, answer explanations, the models' full replies and the text of retrieved passages are not included. The questions come from a subscription question bank (American Academy of Pediatrics PREP Self-Assessment), and the passages from copyrighted reference texts. Questions are identified only by a study number and the question bank edition. Source documents are identified by number. The paper's Multimedia Appendix 3 lists the corpus.

The original scripts in `code/audit.py` and `code/analyze.py` use private study files. The following scripts use only public records.

## Reproduce Table 3

From the repository root, run `python3 code/verify.py` with Python 3.9 or later. No additional packages, model calls or question bank access are required. The script checks the counts and writes [Table 3](results/table3.csv) and [all 293 discordant pairs](results/discordant_pairs.csv).

The [rater instructions](prompts/rater-instructions.md) describe the November audit. In [passage_audit.csv](data/passage_audit.csv), `supported_other_letter` is the single nonkeyed letter recorded in the original rating field `supports_other`. A blank means none was recorded. Only primary ratings determine Table 3. The 60 second ratings measure agreement.

Pair the August answers by model and question ID. Of 348 changes in selected letter, 55 remained incorrect in both conditions. Table 3 includes the 293 changes in correctness.

* **Correct to incorrect.** The audit recorded an alternative for 80 of 160 pairs. For 63, the nonblank letter matched the model’s retrieval answer. This match takes priority over sufficiency. Of the 97 other pairs, 59 had insufficient and 38 had sufficient reconstructed passages.
* **Incorrect to correct.** For 79 of 133 pairs, the set was sufficient and at least one passage supported the key. The other 54 pairs did not meet both conditions.
* **Matched documents.** Compare the ordered list of document IDs, including repetitions, against [the November retrieval](data/retrieval_november_2026.csv). Of 3000 pairs, 2435 matched, including 136 correct-to-incorrect changes and 96 incorrect-to-correct changes.

This reproduces how the recorded ratings were applied. Independent reassessment of the ratings requires the underlying question and passage text. Matching document IDs cannot establish that the same passages appeared in August or that they caused a change in correctness.

## Reproduce Figures 1–3

Run `python3 code/figures.py` with Matplotlib installed. This regenerates [the plotted values](results/figure_values.csv) and the [accuracy](results/fig1_rev2.png), [discordant answer](results/fig2_rev2.png) and [cost](results/fig3_rev2.png) figures from August records. Figure 2 reports Bonferroni-adjusted P values. Figure 3 shows US dollars per 1000 correct answers. For each model and condition, multiply total billed inference cost by 1000 and divide by the number correct. Ratios use unrounded values. Embedding, reranking and hosting costs are excluded.

## Statistics

Accuracy uses Wilson 95% confidence intervals, and paired differences use Newcombe intervals. Each model is compared with itself using exact McNemar tests with Bonferroni adjustment. The pooled comparison uses generalized estimating equations (binomial, logit link, exchangeable correlation, clustered on question). Analysis used Python with statsmodels and SciPy.

## Licence

Code: MIT. Data: CC BY 4.0.
