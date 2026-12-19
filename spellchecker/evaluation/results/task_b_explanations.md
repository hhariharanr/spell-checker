# Task B: generated explanations

## B01 (single-obvious)

- original: The meeting has been moved to tommorow afternoon.
- expected: The meeting has been moved to tomorrow afternoon.
- output:   The meeting has been moved to tomorrow afternoon.

### 'tommorow' (non-word, corrected) -> tomorrow; expected tomorrow

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | tomorrow | 2 | 0.75 | 1.0 | 0.71 | 1.00 | 0.871 |

**Strategy 1 (lexical only)**

- Why flagged: 'tommorow' was flagged because it is not in the lexicon.
- Spelling evidence for 'tomorrow': 'tomorrow' is 2 edits away from 'tommorow' ('m' was typed in place of 'o'; 'o' was typed in place of 'r'), a spelling similarity of 0.75; both words have the pronunciation key TMR.

**Strategy 2 (lexical + context)**

- Why flagged: 'tommorow' was flagged because it is not in the lexicon.
- Spelling evidence: 'tomorrow' is 2 edits away from 'tommorow' ('m' was typed in place of 'o'; 'o' was typed in place of 'r'), a spelling similarity of 0.75; both words have the pronunciation key TMR.
- Context evidence: distilbert-base-uncased (masked language model) gives 'tomorrow' 100% of the probability shared by the 1 competing words.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): The context score is relative to the listed candidates only. In absolute terms the language model gives 'tomorrow' a probability of 0.0046 here; the words it expects most are 'friday', 'thursday', 'wednesday'. The intended word may not be among the candidates.

## B02 (single-obvious)

- original: We must protect the enviroment for our children.
- expected: We must protect the environment for our children.
- output:   We must protect the environment for our children.

### 'enviroment' (non-word, corrected) -> environment; expected environment

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | environment | 1 | 0.91 | 0.5 | 0.77 | 0.86 | 0.836 |
| 2 | environments | 2 | 0.83 | 0.0 | 0.69 | 0.14 | 0.457 |

**Strategy 1 (lexical only)**

- Why flagged: 'enviroment' was flagged because it is not in the lexicon.
- Spelling evidence for 'environment': 'environment' is 1 edit away from 'enviroment' (the letter 'n' was left out), a spelling similarity of 0.91; the pronunciation keys are close.
- Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) 'environment' scores 0.491 and the next candidate 'environments' scores 0.402.

**Strategy 2 (lexical + context)**

- Why flagged: 'enviroment' was flagged because it is not in the lexicon.
- Spelling evidence: 'environment' is 1 edit away from 'enviroment' (the letter 'n' was left out), a spelling similarity of 0.91; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'environment' 86% of the probability shared by the 2 competing words ('environments' gets 14%). Hiding each context word in turn shows that the words that most favour 'environment' over 'environments' are 'the' (about 21 times), 'for' (about 6 times), 'protect' (about 4 times).
- Why 'environment' rather than 'environments': final score 0.836 against 0.457 (lead 0.380). The lead is made up of: spelling similarity +0.030, pronunciation +0.050, word frequency +0.009, fit with the sentence +0.291. The largest part comes from fit with the sentence.
- Counterfactual: 'environment' also ranks first when the sentence context is ignored, so the context confirms the choice rather than creating it.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

## B03 (single-obvious)

- original: Keep the raw and cooked food in seperate boxes.
- expected: Keep the raw and cooked food in separate boxes.
- output:   Keep the raw and cooked food in separate boxes.

### 'seperate' (non-word, corrected) -> separate; expected separate

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | separate | 1 | 0.88 | 1.0 | 0.73 | 0.64 | 0.780 |
| 2 | separated | 2 | 0.78 | 0.5 | 0.67 | 0.15 | 0.490 |
| 3 | desperate | 2 | 0.78 | 0.5 | 0.67 | 0.05 | 0.450 |
| 4 | separates | 2 | 0.78 | 0.5 | 0.61 | 0.06 | 0.445 |
| 5 | operate | 2 | 0.75 | 0.5 | 0.70 | 0.04 | 0.438 |
| 6 | serrate | 2 | 0.75 | 0.5 | 0.45 | 0.00 | 0.395 |

**Strategy 1 (lexical only)**

- Why flagged: 'seperate' was flagged because it is not in the lexicon.
- Spelling evidence for 'separate': 'separate' is 1 edit away from 'seperate' ('e' was typed in place of 'a'), a spelling similarity of 0.88; both words have the pronunciation key SPRT.
- Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) 'separate' scores 0.523 and the next candidate 'separated' scores 0.429.

**Strategy 2 (lexical + context)**

- Why flagged: 'seperate' was flagged because it is not in the lexicon.
- Spelling evidence: 'separate' is 1 edit away from 'seperate' ('e' was typed in place of 'a'), a spelling similarity of 0.88; both words have the pronunciation key SPRT.
- Context evidence: distilbert-base-uncased (masked language model) gives 'separate' 64% of the probability shared by the 12 competing words ('separated' gets 15%). Hiding each context word in turn shows that the words that most favour 'separate' over 'separated' are 'in' (about 2 times), 'cooked' (about 1 times).
- Why 'separate' rather than 'separated': final score 0.780 against 0.490 (lead 0.290). The lead is made up of: spelling similarity +0.039, pronunciation +0.050, word frequency +0.005, fit with the sentence +0.196. The largest part comes from fit with the sentence.
- Counterfactual: 'separate' also ranks first when the sentence context is ignored, so the context confirms the choice rather than creating it.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

## B04 (multiple-plausible)

- original: She wrote the letter with a blue pn.
- expected: She wrote the letter with a blue pen.
- output:   She wrote the letter with a blue pen.

### 'pn' (non-word, corrected) -> pen; expected pen

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | pen | 1 | 0.67 | 0.5 | 0.70 | 0.53 | 0.600 |
| 2 | pin | 1 | 0.67 | 0.5 | 0.71 | 0.11 | 0.431 |
| 3 | pan | 1 | 0.67 | 0.5 | 0.71 | 0.05 | 0.407 |
| 4 | pun | 1 | 0.67 | 0.5 | 0.59 | 0.05 | 0.396 |
| 5 | on | 1 | 0.50 | 0.5 | 0.92 | 0.11 | 0.384 |
| 6 | in | 1 | 0.50 | 0.5 | 0.96 | 0.07 | 0.375 |

**Strategy 1 (lexical only)**

- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence for 'pen': 'pen' is 1 edit away from 'pn' (the letter 'e' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'pin' (0.388) ranks above the recommended 'pen' (0.386). Spelling evidence therefore does NOT account for this recommendation.

**Strategy 2 (lexical + context)**

- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence: 'pen' is 1 edit away from 'pn' (the letter 'e' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'pen' 53% of the probability shared by the 11 competing words ('pin' gets 11%). Hiding each context word in turn shows that the words that most favour 'pen' over 'pin' are 'wrote' (about 11 times), 'She' (about 2 times), 'the' (about 2 times).
- Why 'pen' rather than 'pin': final score 0.600 against 0.431 (lead 0.170). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency -0.002, fit with the sentence +0.171. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'pin' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

## B05 (multiple-plausible)

- original: The farmer milked the cw every morning.
- expected: The farmer milked the cow every morning.
- output:   The farmer milked the cow every morning.

### 'cw' (non-word, corrected) -> cow; expected cow

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | cow | 1 | 0.67 | 1.0 | 0.67 | 0.96 | 0.817 |
| 2 | caw | 1 | 0.67 | 1.0 | 0.53 | 0.00 | 0.421 |
| 3 | co | 1 | 0.50 | 1.0 | 0.78 | 0.02 | 0.386 |
| 4 | cwt | 1 | 0.67 | 0.5 | 0.57 | 0.00 | 0.374 |
| 5 | cwm | 1 | 0.67 | 0.5 | 0.54 | 0.00 | 0.371 |
| 6 | cd | 1 | 0.50 | 0.5 | 0.80 | 0.02 | 0.336 |

**Strategy 1 (lexical only)**

- Why flagged: 'cw' was flagged because it is not in the lexicon.
- Spelling evidence for 'cow': 'cow' is 1 edit away from 'cw' (the letter 'o' was left out), a spelling similarity of 0.67; both words have the pronunciation key K.
- Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) 'cow' scores 0.433 and the next candidate 'caw' scores 0.419.
- Limitation: the two candidates are practically tied on spelling (gap 0.014), so spelling evidence cannot say which one was intended.

**Strategy 2 (lexical + context)**

- Why flagged: 'cw' was flagged because it is not in the lexicon.
- Spelling evidence: 'cow' is 1 edit away from 'cw' (the letter 'o' was left out), a spelling similarity of 0.67; both words have the pronunciation key K.
- Context evidence: distilbert-base-uncased (masked language model) gives 'cow' 96% of the probability shared by the 6 competing words ('caw' gets 0%). Hiding each context word in turn shows that the words that most favour 'cow' over 'caw' are 'milked' (about 16 times), 'the' (about 14 times), 'farmer' (about 3 times).
- Why 'cow' rather than 'caw': final score 0.817 against 0.421 (lead 0.396). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency +0.014, fit with the sentence +0.382. The largest part comes from fit with the sentence.
- Counterfactual: 'cow' also ranks first when the sentence context is ignored, so the context confirms the choice rather than creating it.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

## B06 (multiple-plausible)

- original: He parked the cr in front of the garage.
- expected: He parked the car in front of the garage.
- output:   He parked the car in front of the garage.

### 'cr' (non-word, corrected) -> car; expected car

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | car | 1 | 0.67 | 1.0 | 0.81 | 0.89 | 0.805 |
| 2 | cry | 1 | 0.67 | 1.0 | 0.68 | 0.01 | 0.437 |
| 3 | cur | 1 | 0.67 | 1.0 | 0.63 | 0.01 | 0.433 |
| 4 | cor | 1 | 0.67 | 1.0 | 0.64 | 0.01 | 0.432 |
| 5 | cir | 1 | 0.67 | 0.5 | 0.65 | 0.01 | 0.384 |
| 6 | cdr | 1 | 0.67 | 0.5 | 0.63 | 0.01 | 0.383 |

**Strategy 1 (lexical only)**

- Why flagged: 'cr' was flagged because it is not in the lexicon.
- Spelling evidence for 'car': 'car' is 1 edit away from 'cr' (the letter 'a' was left out), a spelling similarity of 0.67; both words have the pronunciation key KR.
- Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) 'car' scores 0.448 and the next candidate 'cry' scores 0.435.
- Limitation: the two candidates are practically tied on spelling (gap 0.013), so spelling evidence cannot say which one was intended.

**Strategy 2 (lexical + context)**

- Why flagged: 'cr' was flagged because it is not in the lexicon.
- Spelling evidence: 'car' is 1 edit away from 'cr' (the letter 'a' was left out), a spelling similarity of 0.67; both words have the pronunciation key KR.
- Context evidence: distilbert-base-uncased (masked language model) gives 'car' 89% of the probability shared by the 12 competing words ('cry' gets 1%). Hiding each context word in turn shows that the words that most favour 'car' over 'cry' are 'parked' (about 412 times), 'the' (about 173 times), 'in' (about 4 times).
- Why 'car' rather than 'cry': final score 0.805 against 0.437 (lead 0.368). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency +0.013, fit with the sentence +0.355. The largest part comes from fit with the sentence.
- Counterfactual: 'car' also ranks first when the sentence context is ignored, so the context confirms the choice rather than creating it.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

## B07 (wrong-context)

- original: The teacher asked the class to be quite.
- expected: The teacher asked the class to be quiet.
- output:   The teacher asked the class to be quiet.

### 'quite' (real-word, corrected) -> quiet; expected quiet

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | quiet | 1 | 0.80 | 1.0 | 0.70 | 0.70 | 0.769 |
| 2 | quite | 0 | 1.00 | 1.0 | 0.75 | 0.03 | 0.585 |
| 3 | quit | 1 | 0.80 | 1.0 | 0.68 | 0.20 | 0.569 |
| 4 | quote | 1 | 0.80 | 1.0 | 0.79 | 0.04 | 0.514 |
| 5 | suite | 1 | 0.80 | 0.5 | 0.74 | 0.04 | 0.458 |

**Strategy 1 (lexical only)**

- Why flagged: 'quite' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'quiet': 'quiet' is 1 edit away from 'quite' (the adjacent letters 'te' were swapped (should be 'et')), a spelling similarity of 0.80; both words have the pronunciation key KT.
- Limitation: on spelling evidence alone 'quite' (0.575) ranks above the recommended 'quiet' (0.490). Spelling evidence therefore does NOT account for this recommendation.

**Strategy 2 (lexical + context)**

- Why flagged: 'quite' is a valid dictionary word, but the language model finds 'quiet' over 1,000 times more likely in this sentence.
- Spelling evidence: 'quiet' is 1 edit away from 'quite' (the adjacent letters 'te' were swapped (should be 'et')), a spelling similarity of 0.80; both words have the pronunciation key KT.
- Context evidence: distilbert-base-uncased (masked language model) gives 'quiet' 70% of the probability shared by the 5 competing words ('quite' gets 3%). Hiding each context word in turn shows that the words that most favour 'quiet' over 'quite' are 'be' (about 138 times), 'asked' (about 52 times), 'class' (about 4 times).
- Why 'quiet' rather than 'quite': final score 0.769 against 0.585 (lead 0.184). The lead is made up of: spelling similarity -0.080, pronunciation +0.000, word frequency -0.005, fit with the sentence +0.269. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'quite' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): The lead over the next candidate (0.184) is less than twice the required 0.10; treat the correction as probable, not certain.

## B08 (wrong-context)

- original: We ate chocolate ice cream for desert.
- expected: We ate chocolate ice cream for dessert.
- output:   We ate chocolate ice cream for dessert.

### 'desert' (real-word, corrected) -> dessert; expected dessert

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | dessert | 1 | 0.86 | 1.0 | 0.64 | 0.98 | 0.901 |
| 2 | desert | 0 | 1.00 | 1.0 | 0.69 | 0.02 | 0.576 |

**Strategy 1 (lexical only)**

- Why flagged: 'desert' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'dessert': 'dessert' is 1 edit away from 'desert' (the letter 's' was left out), a spelling similarity of 0.86; both words have the pronunciation key TSRT.
- Limitation: on spelling evidence alone 'desert' (0.569) ranks above the recommended 'dessert' (0.507). Spelling evidence therefore does NOT account for this recommendation.

**Strategy 2 (lexical + context)**

- Why flagged: 'desert' is a valid dictionary word, but the language model finds 'dessert' over 1,000 times more likely in this sentence.
- Spelling evidence: 'dessert' is 1 edit away from 'desert' (the letter 's' was left out), a spelling similarity of 0.86; both words have the pronunciation key TSRT.
- Context evidence: distilbert-base-uncased (masked language model) gives 'dessert' 98% of the probability shared by the 2 competing words ('desert' gets 2%). Hiding each context word in turn shows that the words that most favour 'dessert' over 'desert' are 'for' (about 139 times), 'ate' (about 6 times), 'We' (about 3 times).
- Why 'dessert' rather than 'desert': final score 0.901 against 0.576 (lead 0.325). The lead is made up of: spelling similarity -0.057, pronunciation +0.000, word frequency -0.005, fit with the sentence +0.387. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'desert' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

## B09 (wrong-context)

- original: The plain landed safely at the airport.
- expected: The plane landed safely at the airport.
- output:   The plane landed safely at the airport.

### 'plain' (real-word, corrected) -> plane; expected plane

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | plane | 2 | 0.60 | 1.0 | 0.70 | 0.92 | 0.778 |
| 2 | plain | 0 | 1.00 | 1.0 | 0.71 | 0.01 | 0.576 |
| 3 | plan | 1 | 0.80 | 1.0 | 0.79 | 0.04 | 0.516 |
| 4 | pain | 1 | 0.80 | 0.5 | 0.74 | 0.02 | 0.453 |

**Strategy 1 (lexical only)**

- Why flagged: 'plain' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'plane': 'plane' is 2 edits away from 'plain' ('i' was typed in place of 'n'; 'n' was typed in place of 'e'), a spelling similarity of 0.60; both words have the pronunciation key PLN.
- Limitation: on spelling evidence alone 'plain' (0.571) ranks above the recommended 'plane' (0.410). Spelling evidence therefore does NOT account for this recommendation.

**Strategy 2 (lexical + context)**

- Why flagged: 'plain' is a valid dictionary word, but the language model finds 'plane' over 1,000 times more likely in this sentence.
- Spelling evidence: 'plane' is 2 edits away from 'plain' ('i' was typed in place of 'n'; 'n' was typed in place of 'e'), a spelling similarity of 0.60; both words have the pronunciation key PLN.
- Context evidence: distilbert-base-uncased (masked language model) gives 'plane' 92% of the probability shared by the 4 competing words ('plain' gets 1%). Hiding each context word in turn shows that the words that most favour 'plane' over 'plain' are 'The' (about 17 times), 'landed' (about 3 times), 'airport' (about 2 times).
- Why 'plane' rather than 'plain': final score 0.778 against 0.576 (lead 0.202). The lead is made up of: spelling similarity -0.160, pronunciation +0.000, word frequency -0.001, fit with the sentence +0.363. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'plain' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

## B10 (phonetic)

- original: I can here the music from my room.
- expected: I can hear the music from my room.
- output:   I can hear the music from my room.

### 'here' (real-word, corrected) -> hear; expected hear

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | hear | 2 | 0.50 | 1.0 | 0.74 | 0.97 | 0.764 |
| 2 | here | 0 | 1.00 | 1.0 | 0.85 | 0.00 | 0.587 |
| 3 | her | 1 | 0.75 | 1.0 | 0.83 | 0.00 | 0.485 |
| 4 | hire | 1 | 0.75 | 1.0 | 0.73 | 0.00 | 0.475 |
| 5 | hero | 1 | 0.75 | 1.0 | 0.68 | 0.00 | 0.469 |
| 6 | there | 1 | 0.80 | 0.5 | 0.85 | 0.00 | 0.456 |

**Strategy 1 (lexical only)**

- Why flagged: 'here' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'hear': 'hear' is 2 edits away from 'here' ('r' was typed in place of 'a'; 'e' was typed in place of 'r'), a spelling similarity of 0.50; both words have the pronunciation key HR.
- Limitation: on spelling evidence alone 'here' (0.585) ranks above the recommended 'hear' (0.374). Spelling evidence therefore does NOT account for this recommendation.

**Strategy 2 (lexical + context)**

- Why flagged: 'here' is a valid dictionary word, but the language model finds 'hear' over 1,000 times more likely in this sentence.
- Spelling evidence: 'hear' is 2 edits away from 'here' ('r' was typed in place of 'a'; 'e' was typed in place of 'r'), a spelling similarity of 0.50; both words have the pronunciation key HR.
- Context evidence: distilbert-base-uncased (masked language model) gives 'hear' 97% of the probability shared by the 10 competing words ('here' gets 0%). Hiding each context word in turn shows that the words that most favour 'hear' over 'here' are 'can' (over 1,000 times), 'music' (about 36 times), 'the' (about 9 times).
- Why 'hear' rather than 'here': final score 0.764 against 0.587 (lead 0.177). The lead is made up of: spelling similarity -0.200, pronunciation +0.000, word frequency -0.011, fit with the sentence +0.388. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'here' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): The lead over the next candidate (0.177) is less than twice the required 0.10; treat the correction as probable, not certain.

## B11 (phonetic)

- original: Please right your name at the top of the page.
- expected: Please write your name at the top of the page.
- output:   Please right your name at the top of the page.

No word was flagged.

## B12 (phonetic)

- original: The bride walked slowly down the isle.
- expected: The bride walked slowly down the aisle.
- output:   The bride walked slowly down the isle.

No word was flagged.

## B13 (domain-proper)

- original: The patient with tachycardia was given metformin by Dr Subramanian.
- expected: The patient with tachycardia was given metformin by Dr Subramanian.
- output:   The patient with tachycardia was given metformin by Dr Subramanian.

No word was flagged.

Retained: 'Subramanian' was left unchanged because it is capitalised in the middle of a sentence, which marks a proper noun and no similar dictionary word exists.

## B14 (domain-proper)

- original: Flipkart moved its microservices to Kubernetes last year.
- expected: Flipkart moved its microservices to Kubernetes last year.
- output:   Flipkart moved its microservices to Kubernetes last year.

No word was flagged.

Retained: 'Flipkart' was left unchanged because it is not in the lexicon and, being capitalised, may be a name; the closest dictionary word 'flippant' scored 0.75, below the 0.75 required to overrule a capitalised word.

## B15 (domain-proper)

- original: Lemmatization and tokenization are common steps in NLTK and spaCy.
- expected: Lemmatization and tokenization are common steps in NLTK and spaCy.
- output:   Lemmatization and tokenization are common steps in NLTK and spaCy.

No word was flagged.

## B16 (undetermined)

- original: He picked up the pn.
- expected: He picked up the pen. (also acceptable: {"pn": ["pen", "pan", "pin"]})
- output:   He picked up the pen.

### 'pn' (non-word, corrected) -> pen; expected pen / pen / pan / pin

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | pen | 1 | 0.67 | 0.5 | 0.70 | 0.39 | 0.542 |
| 2 | pin | 1 | 0.67 | 0.5 | 0.71 | 0.19 | 0.464 |
| 3 | pan | 1 | 0.67 | 0.5 | 0.71 | 0.12 | 0.437 |
| 4 | pun | 1 | 0.67 | 0.5 | 0.59 | 0.02 | 0.383 |
| 5 | pwn | 1 | 0.67 | 0.5 | 0.51 | 0.00 | 0.369 |
| 6 | in | 1 | 0.50 | 0.5 | 0.96 | 0.04 | 0.362 |

**Strategy 1 (lexical only)**

- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence for 'pen': 'pen' is 1 edit away from 'pn' (the letter 'e' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'pin' (0.388) ranks above the recommended 'pen' (0.386). Spelling evidence therefore does NOT account for this recommendation.

**Strategy 2 (lexical + context)**

- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence: 'pen' is 1 edit away from 'pn' (the letter 'e' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'pen' 39% of the probability shared by the 11 competing words ('pin' gets 19%). Hiding each context word in turn shows that the words that most favour 'pen' over 'pin' are 'up' (about 7 times).
- Why 'pen' rather than 'pin': final score 0.542 against 0.464 (lead 0.078). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency -0.002, fit with the sentence +0.080. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'pin' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (low confidence): The lead over the next candidate (0.078) is less than twice the required 0.04; treat the correction as probable, not certain. The context score is relative to the listed candidates only. In absolute terms the language model gives 'pen' a probability of 0.0035 here; the words it expects most are 'phone', 'receiver', 'camera'. The intended word may not be among the candidates.

## B17 (undetermined)

- original: We sat on the bech for an hour.
- expected: We sat on the bench for an hour. (also acceptable: {"bech": ["bench", "beach"]})
- output:   We sat on the bech for an hour.

### 'bech' (non-word, uncertain) -> beach; expected bench / bench / beach

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | beach | 1 | 0.80 | 1.0 | 0.77 | 0.40 | 0.657 |
| 2 | bench | 1 | 0.80 | 0.5 | 0.67 | 0.53 | 0.649 |
| 3 | beech | 1 | 0.80 | 1.0 | 0.61 | 0.02 | 0.488 |
| 4 | bach | 1 | 0.75 | 1.0 | 0.65 | 0.01 | 0.468 |
| 5 | tech | 1 | 0.75 | 0.5 | 0.77 | 0.01 | 0.432 |
| 6 | beth | 1 | 0.75 | 0.5 | 0.66 | 0.01 | 0.420 |

**Strategy 1 (lexical only)**

- Why flagged: 'bech' was flagged because it is not in the lexicon.
- Spelling evidence for 'beach': 'beach' is 1 edit away from 'bech' (the letter 'a' was left out), a spelling similarity of 0.80; both words have the pronunciation key BX.
- Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) 'beach' scores 0.497 and the next candidate 'beech' scores 0.481.
- Limitation: the two candidates are practically tied on spelling (gap 0.016), so spelling evidence cannot say which one was intended.

**Strategy 2 (lexical + context)**

- Why flagged: 'bech' was flagged because it is not in the lexicon.
- Spelling evidence: 'beach' is 1 edit away from 'bech' (the letter 'a' was left out), a spelling similarity of 0.80; both words have the pronunciation key BX.
- Context evidence: distilbert-base-uncased (masked language model) gives 'beach' 40% of the probability shared by the 12 competing words ('bench' gets 53%). Hiding each context word in turn shows that the words that most favour 'beach' over 'bench' are 'We' (about 8 times), 'hour' (about 2 times).
- Why 'beach' rather than 'bench': final score 0.657 against 0.649 (lead 0.008). The lead is made up of: spelling similarity +0.000, pronunciation +0.050, word frequency +0.010, fit with the sentence -0.052. The largest part comes from pronunciation.
- Counterfactual: 'beach' also ranks first when the sentence context is ignored, so the context confirms the choice rather than creating it.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (low confidence): The original word is KEPT: 'beach' is only a suggestion because its lead of 0.008 over the next candidate is below the required 0.04.

## B18 (undetermined)

- original: The mn arrived late.
- expected: The man arrived late. (also acceptable: {"mn": ["man", "men"]})
- output:   The men arrived late.

### 'mn' (non-word, corrected) -> men; expected man / man / men

| rank | candidate | edits | lexical | phonetic | frequency | context | final |
|---|---|---|---|---|---|---|---|
| 1 | men | 1 | 0.67 | 1.0 | 0.80 | 0.43 | 0.617 |
| 2 | man | 1 | 0.67 | 1.0 | 0.80 | 0.22 | 0.534 |
| 3 | mon | 1 | 0.67 | 1.0 | 0.76 | 0.07 | 0.471 |
| 4 | min | 1 | 0.67 | 1.0 | 0.74 | 0.04 | 0.457 |
| 5 | mun | 1 | 0.67 | 1.0 | 0.56 | 0.00 | 0.425 |
| 6 | in | 1 | 0.50 | 0.5 | 0.96 | 0.06 | 0.368 |

**Strategy 1 (lexical only)**

- Why flagged: 'mn' was flagged because it is not in the lexicon.
- Spelling evidence for 'men': 'men' is 1 edit away from 'mn' (the letter 'e' was left out), a spelling similarity of 0.67; both words have the pronunciation key MN.
- Limitation: on spelling evidence alone 'man' (0.446) ranks above the recommended 'men' (0.446). Spelling evidence therefore does NOT account for this recommendation.

**Strategy 2 (lexical + context)**

- Why flagged: 'mn' was flagged because it is not in the lexicon.
- Spelling evidence: 'men' is 1 edit away from 'mn' (the letter 'e' was left out), a spelling similarity of 0.67; both words have the pronunciation key MN.
- Context evidence: distilbert-base-uncased (masked language model) gives 'men' 43% of the probability shared by the 10 competing words ('man' gets 22%). Hiding each context word in turn shows that the words that most favour 'men' over 'man' are 'arrived' (about 6 times).
- Why 'men' rather than 'man': final score 0.617 against 0.534 (lead 0.083). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency -0.000, fit with the sentence +0.083. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'man' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): The context score is relative to the listed candidates only. In absolute terms the language model gives 'men' a probability of 0.0025 here; the words it expects most are 'train', 'convoy', 'police'. The intended word may not be among the candidates.

## B19 (correct)

- original: The desert is very quiet at night.
- expected: The desert is very quiet at night.
- output:   The desert is very quiet at night.

No word was flagged.

## B20 (correct)

- original: I can hear the plane from here.
- expected: I can hear the plane from here.
- output:   I can hear the plane from here.

No word was flagged.

## B21 (correct)

- original: Write the right answer in the space on the form.
- expected: Write the right answer in the space on the form.
- output:   Write the right answer in the space on the form.

No word was flagged.

