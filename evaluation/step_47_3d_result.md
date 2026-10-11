(.venv) root@CPC-abesp-88GTS:~/projects/wirebond# python evaluation/evaluate_findings.py

normal_001
  expected: ['insufficient_evidence']
  predicted: ['insufficient_evidence']
  primary expected: insufficient_evidence
  top1: True
  top2: True
  TP=1 FP=0 FN=0
  precision=1.000
  recall=1.000
  F1=1.000
  exact set match: True

delay_100ms_001
  expected: ['latency']
  predicted: ['reordering', 'latency']
  primary expected: latency
  top1: False
  top2: True
  TP=1 FP=1 FN=0
  precision=0.500
  recall=1.000
  F1=0.667
  exact set match: False

loss_2pct_001
  expected: ['packet_disappearance']
  predicted: ['packet_disappearance', 'reordering']
  primary expected: packet_disappearance
  top1: True
  top2: True
  TP=1 FP=1 FN=0
  precision=0.500
  recall=1.000
  F1=0.667
  exact set match: False

duplicate_5pct_001
  expected: ['duplication']
  predicted: ['duplication']
  primary expected: duplication
  top1: True
  top2: True
  TP=1 FP=0 FN=0
  precision=1.000
  recall=1.000
  F1=1.000
  exact set match: True

reorder_10pct_001
  expected: ['reordering']
  predicted: ['reordering', 'latency']
  primary expected: reordering
  top1: True
  top2: True
  TP=1 FP=1 FN=0
  precision=0.500
  recall=1.000
  F1=0.667
  exact set match: False

mix_loss_5pct_delay_250ms_001
  expected: ['latency', 'packet_disappearance']
  predicted: ['packet_disappearance', 'reordering', 'latency']
  primary expected: latency
  top1: False
  top2: False
  TP=2 FP=1 FN=0
  precision=0.667
  recall=1.000
  F1=0.800
  exact set match: False

mix_loss_5pct_jitter_25ms_001
  expected: ['latency', 'packet_disappearance']
  predicted: ['packet_disappearance', 'reordering', 'latency']
  primary expected: packet_disappearance
  top1: True
  top2: True
  TP=2 FP=1 FN=0
  precision=0.667
  recall=1.000
  F1=0.800
  exact set match: False

mix_reorder_10pct_loss_5pct_001
  expected: ['packet_disappearance', 'reordering']
  predicted: ['packet_disappearance', 'reordering', 'latency']
  primary expected: packet_disappearance
  top1: True
  top2: True
  TP=2 FP=1 FN=0
  precision=0.667
  recall=1.000
  F1=0.800
  exact set match: False

mix_rate_1mbps_delay_50ms_001
  expected: ['latency']
  predicted: ['packet_disappearance', 'latency']
  primary expected: latency
  top1: False
  top2: True
  TP=1 FP=1 FN=0
  precision=0.500
  recall=1.000
  F1=0.667
  exact set match: False

========================================================================
Aggregate Evaluation
========================================================================
Evaluated scenarios: 9
Top-1 accuracy: 6/9 (66.67%)
Top-2 accuracy: 8/9 (88.89%)
Exact-set accuracy: 2/9 (22.22%)

Macro averages
  Precision: 0.667
  Recall:    1.000
  F1:        0.785

Micro averages
  TP=12 FP=7 FN=0
  Precision: 0.632
  Recall:    1.000
  F1:        0.774
(.venv) root@CPC-abesp-88GTS:~/projects/wirebond# python evaluation/evaluate_findings.py \
    > evaluation/after_directional_latency_v0.5.0-dev.txt
(.venv) root@CPC-abesp-88GTS:~/projects/wirebond# diff -u \
    evaluation/after_disappearance_scoring_v0.5.0-dev.txt \
    evaluation/after_directional_latency_v0.5.0-dev.txt
--- evaluation/after_disappearance_scoring_v0.5.0-dev.txt       2026-10-04 18:14:52.630111504 +0000
+++ evaluation/after_directional_latency_v0.5.0-dev.txt 2026-10-04 19:51:28.143476108 +0000
@@ -97,14 +97,14 @@

 mix_rate_1mbps_delay_50ms_001
   expected: ['latency']
-  predicted: ['packet_disappearance']
+  predicted: ['packet_disappearance', 'latency']
   primary expected: latency
   top1: False
-  top2: False
-  TP=0 FP=1 FN=1
-  precision=0.000
-  recall=0.000
-  F1=0.000
+  top2: True
+  TP=1 FP=1 FN=0
+  precision=0.500
+  recall=1.000
+  F1=0.667
   exact set match: False

 ========================================================================
@@ -112,16 +112,16 @@
 ========================================================================
 Evaluated scenarios: 9
 Top-1 accuracy: 6/9 (66.67%)
-Top-2 accuracy: 7/9 (77.78%)
+Top-2 accuracy: 8/9 (88.89%)
 Exact-set accuracy: 2/9 (22.22%)

 Macro averages
-  Precision: 0.611
-  Recall:    0.889
-  F1:        0.711
+  Precision: 0.667
+  Recall:    1.000
+  F1:        0.785

 Micro averages
-  TP=11 FP=7 FN=1
-  Precision: 0.611
-  Recall:    0.917
-  F1:        0.733
+  TP=12 FP=7 FN=0
+  Precision: 0.632
+  Recall:    1.000
+  F1:        0.774
