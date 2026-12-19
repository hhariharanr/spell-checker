# Task B summary

Spell checking on the 21 sentences: precision 1.000, recall 0.867, F1 0.929, correction accuracy 0.800, false correction rate 0.000.

13 words flagged, 13 with candidates, 10 of them hard cases (spelling evidence tied or pointing elsewhere).

| Criterion | Strategy 1 (lexical) | Strategy 2 (lexical + context) |
|---|---|---|
| C1 decision consistency | 6/13 | 13/13 |
| C2 tie resolution (hard cases) | 0/10 | 10/10 |
| C3 contextual relevance | 0/13 | 12/13 |

| Faithfulness checks, Strategy 2 | Result |
|---|---|
| C4a counterfactual claim verified | 12/12 (100%) |
| C4b decisive-feature claim verified | 12/12 (100%) |
| C4c cited words matter more than other words | 12/12 (100%) |
| C5 edit operations reproduce the candidate | 13/13 (100%) |

C6 calibration (flagged words of Task A and Task B together): 3 of 3 wrong top candidates carried a caution; 16 of 47 right ones were stated with high confidence. Wrong and stated with high confidence: none. Wrong and applied automatically: A09:wagged->tagged (low), A14:payed->played (low).

| Stated confidence | Top candidate right | Top candidate wrong |
|---|---|---|
| high | 16 | 0 |
| medium | 16 | 0 |
| low | 15 | 3 |

## Per flagged word

| id | word | type | decision | recommended | expected | correct | confidence | S1 accounts | hard |
|---|---|---|---|---|---|---|---|---|---|
| B01 | tommorow | non-word | corrected | tomorrow | tomorrow | True | medium | True | False |
| B02 | enviroment | non-word | corrected | environment | environment | True | high | True | False |
| B03 | seperate | non-word | corrected | separate | separate | True | high | True | False |
| B04 | pn | non-word | corrected | pen | pen | True | high | False | True |
| B05 | cw | non-word | corrected | cow | cow | True | high | True | True |
| B06 | cr | non-word | corrected | car | car | True | high | True | True |
| B07 | quite | real-word | corrected | quiet | quiet | True | medium | False | True |
| B08 | desert | real-word | corrected | dessert | dessert | True | high | False | True |
| B09 | plain | real-word | corrected | plane | plane | True | high | False | True |
| B10 | here | real-word | corrected | hear | hear | True | medium | False | True |
| B16 | pn | non-word | corrected | pen | pen/pen/pan/pin | True | low | False | True |
| B17 | bech | non-word | uncertain | beach | bench/bench/beach | True | low | True | True |
| B18 | mn | non-word | corrected | men | man/man/men | True | medium | False | True |

## Perturbation experiment

| pair | target | context A -> output (expected) | context B -> output (expected) | recommendation changed | winner on spelling evidence alone (A / B) | S2 explanation changed | both correct |
|---|---|---|---|---|---|---|---|
| P1 | bak | bank (bank) | back (back) | True | back / back | True | True |
| P2 | pn | pen (pen) | pan (pan) | True | pin / pin | True | True |
| P3 | bech | beach (beach) | bench (bench) | True | beach / beach | True | True |
| P4 | peace | piece (piece) | peace (peace) | True | peace / peace | True | True |
| P5 | form | from (from) | form (form) | True | form / form | True | True |
| P6 | desert | dessert (dessert) | desert (desert) | True | desert / desert | True | True |
| P7 | there | their (their) | there (there) | True | there / there | True | True |
