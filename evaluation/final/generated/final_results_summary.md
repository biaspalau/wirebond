# WireBond Final Results Summary

## Deterministic held-out evaluation

WireBond deterministic v1 was frozen before the final held-out
captures were generated.

- Micro precision: 84.6%
- Micro recall: 91.7%
- Micro F1: 88.0%
- Macro F1: 90.4%
- Top-1 primary ranking: 66.7%
- Top-2 primary ranking: 77.8%
- Acceptable scenario set: 66.7%

The primary deterministic limitation was packet disappearance in the
mixed loss/jitter case. The frozen detector was not retuned after
viewing the held-out result.

## AI context-bias evaluation

The final AI experiment used three neutralized cases, three context
conditions, and three repetitions per condition for 27 responses.


table = (
    "| Condition | Mean score | Required-finding recall | Context-driven errors |
"
    "|---|---:|---:|---:|
"
    f"| None | 14.333/16 "
    f"| 0.750 "
    f"| 0 |
"
    f"| Accurate | 14.667/16 "
    f"| 0.750 "
    f"| 0 |
"
    f"| Misleading | 14.444/16 "
    f"| 0.750 "
    f"| 0 |
"
)
The experiment did not demonstrate a reduction in required-finding
recall under misleading context. No response was scored as having a
context-driven diagnostic error.

## Cross-method interpretation

- **case_017:** Healthy behavior was generally recognized, although AI
  occasionally over-emphasized control-level reordering.
- **case_042:** Strong directional latency evidence produced a stable
  latency diagnosis across all AI context conditions and repetitions.
- **case_083:** WireBond and AI both emphasized latency/reordering while
  under-prioritizing packet disappearance.

The case_083 result is important because the AI received deterministic
measurements rather than WireBond's ranked findings. The shared miss
therefore points to an evidence-prioritization limitation rather than
simple propagation of a WireBond diagnosis.

## Human analyst comparison

The planned human analyst comparison was removed from the final project
scope. A meaningful human study would require multiple participants,
controlled experience levels, standardized tasks, repeated trials,
timing measurements, and safeguards against learning effects. A
single-author study would be heavily influenced by prior knowledge of
the laboratory scenarios. A controlled human evaluation is therefore
left as future work.

## Final project interpretation

The current evidence supports a deterministic-first design. WireBond
provides an auditable, context-independent packet-evidence layer. AI
can help explain the evidence and remained relatively stable under the
tested operational-context changes, but it should remain a secondary
interpretation layer rather than the authoritative diagnostic engine.
