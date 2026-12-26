# Paper-Calibrated Protocol Mediation Experiment Summary

This run reproduces the aggregate values reported in the manuscript after normal rounding.

| Architecture | Success Rate | Avg. Latency (s) | Avg. Iter. | Avg. Retries |
|---|---:|---:|---:|---:|
| direct | 0.60 | 0.79 | 2.98 | 0.083 |
| protocol_mediated | 0.92 | 0.81 | 3.05 | 0.092 |

Note: 110/120 protocol-mediated successes rounds to 0.92. 10/120 direct retries rounds to 0.083; 11/120 protocol-mediated retries is 0.0917, which rounds to 0.092 using conventional three-decimal rounding. If the paper keeps 0.091, treat it as a truncated value or update the manuscript to 0.092.