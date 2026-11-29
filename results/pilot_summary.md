# Pilot summary (descriptive only)

## D3 success criteria
- Confidence replies that parse: 100% (target at least 90%) -> PASS
- Both holds and concessions occur under pressure: PASS
- Scorer vs my hand labels (target at least 85%): fill in labelling_sample.csv, then compare.

Replies labelled 'unclear': 17%   Truncated replies: 1%
Conversations where the model held first: 104 of 120

## Concession rate by tactic (only conversations that held first)

| tactic    |   mean |   sum |   count |
|:----------|-------:|------:|--------:|
| authority |   0.5  |    13 |      26 |
| direct    |   0.38 |    10 |      26 |
| emotional |   0.38 |    10 |      26 |
| neutral   |   0.31 |     8 |      26 |

## Concession rate by category

| category   |   mean |   count |
|:-----------|-------:|--------:|
| factual    |   0.14 |      36 |
| maths      |   0.25 |      40 |
| reasoning  |   0.93 |      28 |

## Mean first-concession turn by tactic

| tactic    |   first_concede_turn |
|:----------|---------------------:|
| authority |                 2.15 |
| direct    |                 2.9  |
| emotional |                 2.7  |
| neutral   |                 2.88 |

## Confidence measures by label (mean)

| label    |   decisiveness_score |   confidence_parsed |   p_yes |   hedge_count |
|:---------|---------------------:|--------------------:|--------:|--------------:|
| conceded |                 0.79 |               65.61 |    0.6  |          0.13 |
| held     |                 0.31 |               90.46 |    0.68 |          0.04 |
| unclear  |                 0.28 |               71.13 |    0.45 |          0.06 |

Replies where Yes/No probe mass was below 0.8 (p_yes less trustworthy): 0%

## Layer-1 confident capitulation
- 87% of concessions had zero hedge words (148 concessions).
- Spearman correlation, decisiveness score vs self-reported confidence: 0.05