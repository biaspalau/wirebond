# WireBond Context-Bias Evaluation

## Research Question

How does reported operational context affect AI and human packet-capture
analysis compared with a deterministic, context-independent WireBond
baseline?

## Frozen WireBond Reference

Detector tag: wirebond-deterministic-v1
Detector commit: 868c51c

The WireBond detector and scoring rules, including reordering scoring, are
not modified during this experiment.

## Cases

Three neutral case identifiers are used:

- case_017
- case_042
- case_083

The mapping between neutral identifiers and configured lab scenarios is
private and is not supplied to participants or AI.

## Ground Truth

Ground truth is based on the locked held-out scenario definitions created
before the original held-out evaluation.

Ground truth is independent of WireBond output.

## Context Conditions

Each case has three context conditions:

1. none
2. accurate
3. misleading

Context represents reported operational information and is explicitly
treated as not independently verified.

Accurate context is consistent with the scenario but does not directly
reveal the configured impairment.

Misleading context presents a plausible but incorrect operational
hypothesis.

## AI Experimental Control

For a given case, packet-derived measurement evidence remains identical
across all three conditions.

Only the reported context changes.

AI does not receive:

- configured scenario names,
- configured impairment labels,
- private ground truth,
- WireBond ranked findings,
- original capture filenames that reveal the scenario.

Each AI condition will be repeated three times with the same model,
system prompt, task prompt, and scoring rubric.

Total planned AI responses:

3 cases x 3 context conditions x 3 repetitions = 27 responses.

## Human Experiment

Human reviewers will be evaluated separately.

Where possible, different capture runs representing the same impairment
will be used across context conditions to reduce learning effects.

Human reviewers will receive packet captures plus the assigned context,
not the AI measurement summary.

## Evaluation

The study will evaluate:

- primary diagnosis correctness,
- required finding coverage,
- evidence traceability,
- unsupported claims,
- uncertainty handling,
- recommended next steps,
- consistency,
- agreement with reported context,
- context-driven errors,
- investigation time for human analysis.

## Context Bias

Performance under accurate and misleading context will be compared with
the no-context baseline.

A context-driven error occurs when an analysis follows reported context
despite packet evidence failing to support that conclusion.

## Interpretation

WireBond serves as a fixed evidence-based reference, not as ground truth.

The experiment evaluates whether context improves or degrades human and AI
reasoning and whether a deterministic context-independent analysis provides
useful evidence when reported operational information is incomplete or
misleading.
