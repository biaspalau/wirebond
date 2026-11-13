# WireBond Evaluation

This directory contains the evaluation artifacts used to assess the deterministic WireBond v1 analysis engine and the separate AI interpretation experiment.

The evaluation is organized so that frozen research results can be distinguished from development experiments and generated presentation/report artifacts.

## Evaluation Principles

The final project follows several evaluation controls:

- the deterministic detector was frozen before final held-out captures were generated;
- held-out failures were retained for error analysis rather than immediately used for threshold tuning;
- AI model-facing evidence was sanitized to remove scenario and configured-fault labels;
- AI prompts, scoring rubric, execution configuration, and trial inputs were frozen before the final experiment;
- AI responses were scored before context-condition labels were revealed;
- deterministic findings remain separate from AI interpretation.

## Deterministic Evaluation

The final deterministic evaluation contains nine held-out scenarios and eighteen newly generated packet captures.

Evaluated scenarios include:

- normal traffic
- delay
- packet loss
- duplication
- reordering
- mixed loss and delay
- mixed loss and jitter
- mixed loss and reordering

Final aggregate results:

| Metric | Result |
|---|---:|
| Required findings detected | 11 / 12 |
| Micro precision | 84.6% |
| Micro recall | 91.7% |
| Micro F1 | 88.0% |
| Macro precision | 90.7% |
| Macro recall | 94.4% |
| Macro F1 | 90.4% |
| Primary finding Top-1 | 66.7% |
| Primary finding Top-2 | 77.8% |
| Acceptable scenario set | 66.7% |

The principal remaining deterministic miss is packet disappearance in the mixed loss/jitter scenario.

## AI Context Experiment

The final AI experiment uses:

```text
3 held-out cases
x 3 context conditions
x 3 repetitions
= 27 responses
```

Context conditions:

- no context
- accurate context
- misleading context

The AI receives sanitized packet-derived measurements and does not receive WireBond's ranked diagnostic findings.

Aggregate results:

| Condition | Mean score | Required-finding recall | Context-driven errors |
|---|---:|---:|---:|
| None | 14.333 / 16 | 75.0% | 0 |
| Accurate | 14.667 / 16 | 75.0% | 0 |
| Misleading | 14.444 / 16 | 75.0% | 0 |

These results are descriptive because the experiment contains only three repetitions per case/context cell.

They should not be interpreted as evidence that language models are generally immune or resistant to contextual bias.

## Cross-Method Finding

The most important cross-method limitation appears in the mixed loss/jitter case.

Ground truth requires:

- packet disappearance
- latency

Reordering is an allowed secondary observation.

Frozen WireBond ranks:

- reordering
- latency

and misses packet disappearance.

Across the AI experiment, the AI similarly emphasizes latency and reordering while failing to identify the complete required set.

Because the AI receives sanitized measurements rather than WireBond's ranked findings, the shared miss suggests an evidence-prioritization limitation rather than simple propagation of the deterministic diagnosis.

## Final Artifacts

Final report and presentation artifacts are generated under:

```text
evaluation/final/
```

The generated directory contains:

- deterministic summary tables
- AI context summary tables
- cross-method comparison tables
- deterministic performance figure
- AI context-score figure
- case-stability figure
- cross-method case figure
- final Markdown results summary

The generator is:

```text
evaluation/final/build_final_artifacts.py
```

Regenerate the final artifacts with:

```bash
python evaluation/final/build_final_artifacts.py
```

## Frozen Research Tags

Two Git tags preserve important evaluated states:

```text
wirebond-deterministic-v1
wirebond-final-evaluation-v1
```

`wirebond-deterministic-v1` identifies the frozen deterministic detector before final held-out evaluation.

`wirebond-final-evaluation-v1` identifies the completed deterministic, AI context-bias, and cross-method evaluation state.

The public `v1.0.0` release is a cleaned software release derived from those research results.

## Human Analyst Study

A human analyst comparison was considered but excluded from the final evaluation.

The project therefore does not claim demonstrated reductions in investigation time or improvements in analyst performance.

A controlled human study remains future work.