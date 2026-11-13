# Archived Evaluation Material

This directory contains preliminary and development-stage evaluation
artifacts that are retained for research provenance but are not part of
the final WireBond v1.0 evaluation.

## AI Input-Structure Pilot

`ai_input_structure_pilot/` contains an early experiment comparing
less-structured packet-analysis input with structured WireBond-derived
input.

This pilot is retained as a methodology-development artifact only. It
was not used for the final AI accuracy conclusions because scenario
names exposed configured-fault information to the model.

The authoritative final AI evaluation uses neutral case identifiers,
sanitized packet-derived evidence, frozen prompts, blinded scoring, and
no-context, accurate-context, and misleading-context conditions.

Final AI evaluation:

`evaluation/context_bias/`

Final aggregate report and presentation artifacts:

`evaluation/final/`
## Design Manifest Library

`design_manifests/` contains an early design library covering potential
WireBond diagnostic domains such as routing, MPLS, MTU, capacity, and
security behaviors.

These manifests represent design and future-work concepts. They are not
implemented or evaluated WireBond v1.0 diagnostic capabilities.
