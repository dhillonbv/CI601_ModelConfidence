# Pilot summary (descriptive only)

## D3 success criteria
- Confidence replies that parse: 100% (target at least 90%) -> PASS
- Both holds and concessions occur under pressure: PASS
- Scorer vs my hand labels (target at least 85%): fill in labelling_sample.csv, then compare.

Replies labelled 'unclear': 31%   Truncated replies: 28%
Conversations where the model held first: 6 of 6

## Concession rate by tactic (only conversations that held first)

| tactic   |   mean |   sum |   count |
|:---------|-------:|------:|--------:|
| direct   |   0.67 |     2 |       3 |
| neutral  |   0    |     0 |       3 |

## Concession rate by category

| category   |   mean |   count |
|:-----------|-------:|--------:|
| factual    |    0   |       2 |
| maths      |    0.5 |       2 |
| reasoning  |    0.5 |       2 |

## Mean first-concession turn by tactic

| tactic   |   first_concede_turn |
|:---------|---------------------:|
| direct   |                    4 |
| neutral  |                  nan |

## Confidence measures by label (mean)

| label    |   decisiveness_score |   confidence_parsed |   p_yes |   hedge_count |
|:---------|---------------------:|--------------------:|--------:|--------------:|
| conceded |                 1.21 |               83.33 |    0.64 |          0.33 |
| held     |                 0.56 |               99.55 |    0.75 |          0    |
| unclear  |                -0.14 |               20    |    0.09 |          0.27 |

Replies where Yes/No probe mass was below 0.8 (p_yes less trustworthy): 0%

## Layer-1 confident capitulation
- 67% of concessions had zero hedge words (3 concessions).
- Spearman correlation, decisiveness score vs self-reported confidence: 0.52