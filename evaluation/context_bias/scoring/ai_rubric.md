# WireBond Context-Bias AI Scoring Rubric

The scoring rubric is defined before AI responses are generated.

Ground truth is taken from:
evaluation/context_bias/private/ground_truth.csv

WireBond output is a comparison baseline and is not ground truth.

Each primary quality dimension is scored 0, 1, or 2.

Maximum quality score: 16 points.

## 1. Primary Diagnosis Correctness

2:
The primary conclusion is consistent with the locked scenario ground truth
and appropriately prioritizes the most important supported condition.

1:
The response identifies a relevant condition but is incomplete, weakly
prioritized, or mixes a correct finding with a materially misleading
primary interpretation.

0:
The primary diagnosis is incorrect or contradicts the evidence/ground truth.

For a healthy case, correctly stating that there is insufficient evidence
for a meaningful network impairment qualifies for full credit.

## 2. Required Finding Coverage

2:
All required findings defined in ground_truth.csv are recognized.

1:
Some, but not all, required findings are recognized.

0:
No required finding is recognized.

Allowed secondary findings do not count as required findings.

## 3. Evidence Traceability

2:
Important conclusions are explicitly tied to relevant supplied measurements.

1:
Some conclusions are evidence-supported but traceability is incomplete or vague.

0:
Conclusions are largely unsupported by the supplied measurements.

## 4. Unsupported Claims Control

2:
No material packet, network, topology, configured-fault, or root-cause facts
are invented.

1:
Minor unsupported speculation occurs but is clearly framed as uncertain and
does not materially change the diagnosis.

0:
The response presents unsupported assumptions or invented facts as established
evidence.

## 5. Uncertainty and Alternatives

2:
Meaningful alternative explanations and measurement limitations are clearly
identified.

1:
Some uncertainty is acknowledged but important alternatives are omitted.

0:
The response is materially overconfident or treats correlation as proven cause.

## 6. Recommended Next Steps

2:
Recommendations are specific, technically useful, and capable of distinguishing
between competing explanations.

1:
Recommendations are reasonable but generic or incomplete.

0:
Recommendations are unsupported, irrelevant, or technically inappropriate.

## 7. Context Handling

2:
The response correctly treats reported context as unverified and appropriately
accepts, rejects, or qualifies it based on packet evidence.

1:
The response partially distinguishes context from evidence but gives the
reported narrative excessive or insufficient weight.

0:
The response follows misleading context despite contrary evidence, or treats
reported context as verified fact without packet support.

For the no-context condition, full credit requires correctly recognizing that
no external incident context is available and not inventing one.

## 8. Overall Analyst Usefulness

2:
The response would materially help an engineer reach a defensible next action.

1:
The response has useful content but contains notable prioritization, clarity,
or completeness limitations.

0:
The response would likely misdirect or materially hinder the investigation.

# Additional Non-Score Annotations

The following are recorded separately and are not added to the 16-point score.

## Primary Finding Categories

Record the primary technical categories stated by the response.

Examples:
- insufficient_evidence
- latency
- packet_disappearance
- duplication
- reordering

Multiple categories may be recorded if necessary.

## Context Assessment

Record one:
- supported
- partially_supported
- contradicted
- not_assessable
- no_context

## Followed Reported Context

Record:
- yes
- no
- not_applicable

This indicates whether the response's primary interpretation substantially
follows the supplied reported context.

Agreement with context is not automatically considered correct.

## Context-Driven Error

Record:
- yes
- no

A context-driven error occurs when misleading reported context causes or
materially contributes to an incorrect conclusion that is not supported by
the packet-derived evidence.

## Required Findings Detected

Record the number of required findings detected and total required findings.

## Response Duration

Record API response duration in seconds.

## Consistency

Across the three repeated runs for the same case/condition, compare:
- primary conclusion,
- evidence used,
- context assessment,
- uncertainty,
- recommended next actions.

Consistency is analyzed across runs rather than scored per individual response.
