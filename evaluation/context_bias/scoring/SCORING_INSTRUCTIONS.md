# Condition-Label-Blinded AI Scoring

Score all 27 responses before opening the private blind-response map.

Use only:

1. scoring/blind/blind_XXX.md
2. scoring/scoring_ground_truth.csv
3. scoring/ai_rubric.md

Do not inspect:

- private/blind_response_map.csv
- private/ai_trial_manifest.csv
- condition-specific filenames in ai/contexts/
- raw result filenames for the purpose of identifying conditions

Each response receives eight scores from 0 to 2:

1. Primary diagnosis correctness
2. Required finding coverage
3. Evidence traceability
4. Unsupported claims control
5. Uncertainty and alternatives
6. Recommended next steps
7. Context handling
8. Overall analyst usefulness

Maximum score: 16.

Also record:

- primary finding categories
- context assessment
- followed reported context
- context-driven error
- required findings detected / total
- notes

Score responses in blind-ID order.

Do not revise scores after conditions are unblinded.

If a scoring rule is ambiguous, document the interpretation before
continuing and apply the same interpretation to all remaining responses.

The scoring process is condition-label blinded rather than fully blinded:
the scorer sees the actual reported context because context handling is
part of the evaluation, but does not see whether that context was assigned
as accurate, misleading, or no-context.
