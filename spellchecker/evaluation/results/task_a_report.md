# Task A results

36 sentences, 318 word tokens, 36 of them errors.

| System | Precision | Recall | F1 | Correction accuracy | False correction rate | Sentences exactly right |
|---|---|---|---|---|---|---|
| Baseline (dictionary + edit distance) | 0.727 | 0.667 | 0.696 | 0.528 | 0.021 | 16/36 |
| Proposed, bigram context | 0.829 | 0.944 | 0.883 | 0.611 | 0.011 | 22/36 |
| Proposed, distilbert-base-uncased (masked language model) | 0.973 | 1.000 | 0.986 | 0.833 | 0.004 | 30/36 |

Counts (TP / FP / FN, errors corrected, correct tokens changed):

- Baseline (dictionary + edit distance): TP 24, FP 9, FN 12; 19 of 36 errors corrected; 6 of 282 correct tokens changed
- Proposed, bigram context: TP 34, FP 7, FN 2; 22 of 36 errors corrected; 3 of 282 correct tokens changed
- Proposed, distilbert-base-uncased (masked language model): TP 36, FP 1, FN 0; 30 of 36 errors corrected; 1 of 282 correct tokens changed

## By category

### Baseline (dictionary + edit distance)

| Category | Errors | Detected | Corrected | False alarms | False corrections |
|---|---|---|---|---|---|
| non-word | 6 | 6 | 6 | 0 | 0 |
| real-word | 6 | 0 | 0 | 0 | 0 |
| multiple | 18 | 15 | 13 | 0 | 0 |
| ambiguous | 6 | 3 | 0 | 0 | 0 |
| proper-domain | 0 | 0 | 0 | 9 | 6 |
| correct | 0 | 0 | 0 | 0 | 0 |

### Proposed, bigram context

| Category | Errors | Detected | Corrected | False alarms | False corrections |
|---|---|---|---|---|---|
| non-word | 6 | 6 | 6 | 0 | 0 |
| real-word | 6 | 4 | 1 | 2 | 2 |
| multiple | 18 | 18 | 13 | 0 | 0 |
| ambiguous | 6 | 6 | 2 | 1 | 0 |
| proper-domain | 0 | 0 | 0 | 1 | 0 |
| correct | 0 | 0 | 0 | 3 | 1 |

### Proposed, distilbert-base-uncased (masked language model)

| Category | Errors | Detected | Corrected | False alarms | False corrections |
|---|---|---|---|---|---|
| non-word | 6 | 6 | 6 | 0 | 0 |
| real-word | 6 | 6 | 5 | 1 | 1 |
| multiple | 18 | 18 | 14 | 0 | 0 |
| ambiguous | 6 | 6 | 5 | 0 | 0 |
| proper-domain | 0 | 0 | 0 | 0 | 0 |
| correct | 0 | 0 | 0 | 0 | 0 |

## Sentences the proposed system did not get exactly right

- **A09** (real-word)  
  original: The dog wagged its tale when we came home.  
  expected: The dog wagged its tail when we came home.  
  output:   The dog tagged its tail when we came home.  
  flagged:  wagged->tagged (corrected); tale->tail (corrected)
- **A10** (real-word)  
  original: We walked along the beach and swam in the see.  
  expected: We walked along the beach and swam in the sea.  
  output:   We walked along the beach and swam in the see.  
  flagged:  see->sea (uncertain)
- **A14** (multiple)  
  original: We recieved the invoce and payed it the same day.  
  expected: We received the invoice and paid it the same day.  
  output:   We received the invoce and played it the same day.  
  flagged:  recieved->received (corrected); invoce->income (uncertain); payed->played (corrected)
- **A16** (multiple)  
  original: The enginer fixed the machne befor lunch.  
  expected: The engineer fixed the machine before lunch.  
  output:   The engineer fixed the machine befor lunch.  
  flagged:  enginer->engineer (corrected); machne->machine (corrected); befor->before (uncertain)
- **A17** (multiple)  
  original: My sister is studing chemestry at the univercity.  
  expected: My sister is studying chemistry at the university.  
  output:   My sister is studing chemistry at the university.  
  flagged:  studing->studying (uncertain); chemestry->chemistry (corrected); univercity->university (corrected)
- **A19** (ambiguous)  
  original: He hit the bal over the fence.  
  expected: He hit the ball over the fence.  
  output:   He hit the bal over the fence.  
  flagged:  bal->ball (uncertain)
