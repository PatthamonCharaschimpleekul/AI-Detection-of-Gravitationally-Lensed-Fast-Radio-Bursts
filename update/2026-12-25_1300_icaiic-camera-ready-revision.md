# Update: ICAIIC camera-ready revision (paper accepted, #1571383956)

- **Date/time:** 2026-12-25
- **Branch:** `icaiic-camera-ready`, from `icaiic-stage5-final`
- **Pipeline box:** `07_deliverables/paper_icaiic`
- **Scope:** reviewer points that existing results answer. The only new measurement is inference speed.

## What we did
| Reviewer point | Change in `main.tex` | Source |
|---|---|---|
| R1, R2, R3: nuisance ranges and priors | New "Nuisance ranges" paragraph (Sec. IV); the 1 ms limit is called an assumption | `inject.py`, update 1340 |
| R1: recall below 1% FPR, false alarms | New "Operating point" paragraph (Sec. VII) | update 1240 |
| R1: cross-source pairs are easy negatives | Gap stated; same-transit pairs proposed for the search phase (Sec. VII) | plan 1223 decision 1 |
| R1: realized FPR 1.5 to 3.4% | Added to the abstract | update 1240 |
| R1: "about twice as often" | Replaced by the recalls with intervals and the 1 ms range | Table I |
| R1, R2: 0.05 reproduction offset | Hardware and versions (Sec. VI); possible causes, not isolated (Sec. IX) | plan 1347, update 1336 |
| R1: public code | Repository link in the Conclusion | |
| R3: effect of the assumptions | Stress-set recall added (Sec. IX) | `numbers_stage5.tex` |
| R3: model complexity and speed | Parameter counts and pairs per second; model 6 is the largest and slowest learned model (Sec. VII) | `models.py`, `02_benchmark/speed.py` |

**Cut to stay at 6 pages:** Fig. 5 (`fig_transit.pdf`, file kept), the wide-scattering clause of the deviation paragraph, the
host-DM sentence, and repeated wording in Secs. I, II, VI to X.

## Results
**Inference speed** (`speed.py`; RTX 5070 Ti Laptop, torch 2.13.0+cu130, bf16, both orders, batch 128; median of 7 rounds, a second run agrees within 1%):

| Model | Parameters | Pairs/s |
|---|---|---|
| 4 two-channel CNN | 71,700 | 3195 |
| 5 classic Siamese | 96,228 | 1759 |
| 7 cross-attention | 105,508 | 1619 |
| 6 (ours) | 259,365 | 528 |

The 1149 pairs/s of model 6 in the paper is from the second machine (desktop GPU), so it is not comparable with this table.

**Paper build:** 6 pages, 0 overfull boxes, no undefined references, no Type 3 fonts, abstract 249 words.

## Next
- R1: recall at 0.1% FPR over all 80 sources needs the out-of-fold scores on the second machine.
- Data workers on the original machine: `run_all.sh` says 12, update 2050 says 14. The paper gives no number.
- Repository: push the `benchmark-v1` tag, merge into `main`, add a license (the authors choose it). `requirements.txt` is added.
