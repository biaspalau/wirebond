# WireBond Packet Matching

## Purpose

WireBond correlates observations of the same logical network packet across
multiple packet-capture observation points.

The packet matcher does not treat packet absence as automatic proof of
network loss. Matching produces evidence that later diagnostic analyzers can
correlate with retransmissions, capture metadata, ordering changes, and
scenario ground truth.

## Initial Scope

The initial packet matcher supports TCP over IPv4/IPv6 where normalized
source/destination addressing and TCP metadata are visible at both capture
points.

The MVP assumes:

- no NAT between capture points;
- packet headers remain available;
- both captures observe the same traffic;
- the controlled lab captures share a host clock;
- timestamp differences are used for candidate selection but are not part
  of packet fingerprints.

## Fingerprint

The current TCP fingerprint contains:

- protocol;
- source IP;
- destination IP;
- source port;
- destination port;
- TCP sequence;
- TCP acknowledgement;
- TCP flags;
- TCP payload length;
- IPv4 ID when available.

The fingerprint intentionally excludes mutable/observation-specific values:

- frame number;
- timestamp;
- capture ID;
- TTL/hop limit;
- DSCP;
- MPLS labels.

## Multiple Candidates

WireBond stores:

`fingerprint -> list[PacketRecord]`

rather than:

`fingerprint -> PacketRecord`

because repeated packets may legitimately have the same fingerprint.

Candidate lists are sorted by timestamp and frame number. Each Capture B
candidate may be consumed at most once.

## Matching

For every eligible Capture A packet:

1. calculate its fingerprint;
2. retrieve Capture B candidates with the same fingerprint;
3. discard candidates already matched;
4. discard candidates outside the configured time window;
5. prefer the candidate with the smallest timestamp difference;
6. mark the selected candidate as consumed.

Remaining A packets become `only_a` observations.

Remaining B packets become `only_b` observations.

## Interpretation Limits

`only_a` does not by itself prove network packet loss.

Possible explanations include:

- network loss;
- capture loss;
- asymmetric capture boundaries;
- timestamp/correlation error;
- segmentation or receive offload;
- encapsulation/NAT transformation;
- incomplete capture visibility.

Likewise, `only_b` does not by itself prove network duplication.

Higher-level findings require additional evidence correlation.

## Clock Considerations

The controlled WireBond Linux-namespace lab uses a common host clock, making
raw cross-capture timestamp differences useful for experiments.

For independently captured production PCAPs, raw timestamp differences also
contain clock offset and drift. Future WireBond versions will model clock
alignment separately from one-way network delay.
