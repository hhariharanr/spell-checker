# Failure and challenging cases: evidence and explanations

## F1 (from A09)

- input:    The dog wagged its tale when we came home.
- expected: The dog wagged its tail when we came home.
- output:   The dog tagged its tail when we came home.

### 'wagged' (real-word, corrected) -> tagged, confidence low

candidates (word, edits, lexical, context, absolute LM probability, final): tagged 1 0.83 0.86 0.00000 0.795; wagged 0 1.00 0.14 0.00000 0.601

language model's own top guesses: told (0.45), tells (0.11), remembered (0.04), recounts (0.03), recounted (0.02)

Strategy 1:
- Why flagged: 'wagged' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'tagged': 'tagged' is 1 edit away from 'wagged' ('w' was typed in place of 't'), a spelling similarity of 0.83; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'wagged' (0.545) ranks above the recommended 'tagged' (0.451). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'wagged' is a valid dictionary word, but the language model finds 'tagged' about 232 times more likely in this sentence.
- Spelling evidence: 'tagged' is 1 edit away from 'wagged' ('w' was typed in place of 't'), a spelling similarity of 0.83; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'tagged' 86% of the probability shared by the 2 competing words ('wagged' gets 14%). Hiding each context word in turn shows that the words that most favour 'tagged' over 'wagged' are 'came' (about 2 times), 'when' (about 1 times).
- Why 'tagged' rather than 'wagged': final score 0.795 against 0.601 (lead 0.194). The lead is made up of: spelling similarity -0.067, pronunciation -0.050, word frequency +0.023, fit with the sentence +0.288. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'wagged' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (low confidence): The lead over the next candidate (0.194) is less than twice the required 0.10; treat the correction as probable, not certain. The context score is relative to the listed candidates only. In absolute terms the language model gives 'tagged' a probability of 0.0000 here; the words it expects most are 'told', 'tells', 'remembered'. The intended word may not be among the candidates.

### 'tale' (real-word, corrected) -> tail, confidence medium

candidates (word, edits, lexical, context, absolute LM probability, final): tail 2 0.50 0.93 0.93410 0.741; tale 0 1.00 0.02 0.00001 0.577; tall 1 0.75 0.01 0.00000 0.471; dale 1 0.75 0.01 0.00000 0.470; tile 1 0.75 0.00 0.00000 0.467; table 1 0.80 0.00 0.00000 0.450

language model's own top guesses: tail (0.93), nose (0.01), tails (0.01), horn (0.01), head (0.01)

Strategy 1:
- Why flagged: 'tale' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'tail': 'tail' is 2 edits away from 'tale' ('l' was typed in place of 'i'; 'e' was typed in place of 'l'), a spelling similarity of 0.50; both words have the pronunciation key TL.
- Limitation: on spelling evidence alone 'tale' (0.568) ranks above the recommended 'tail' (0.368). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'tale' is a valid dictionary word, but the language model finds 'tail' over 1,000 times more likely in this sentence.
- Spelling evidence: 'tail' is 2 edits away from 'tale' ('l' was typed in place of 'i'; 'e' was typed in place of 'l'), a spelling similarity of 0.50; both words have the pronunciation key TL.
- Context evidence: distilbert-base-uncased (masked language model) gives 'tail' 93% of the probability shared by the 13 competing words ('tale' gets 2%). Hiding each context word in turn shows that the words that most favour 'tail' over 'tale' are 'wagged' (about 851 times), 'its' (about 435 times), 'dog' (about 7 times).
- Why 'tail' rather than 'tale': final score 0.741 against 0.577 (lead 0.164). The lead is made up of: spelling similarity -0.200, pronunciation +0.000, word frequency +0.000, fit with the sentence +0.364. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'tale' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): The lead over the next candidate (0.164) is less than twice the required 0.10; treat the correction as probable, not certain.

## F2 (from A14)

- input:    We recieved the invoce and payed it the same day.
- expected: We received the invoice and paid it the same day.
- output:   We received the invoce and played it the same day.

### 'recieved' (non-word, corrected) -> received, confidence medium

candidates (word, edits, lexical, context, absolute LM probability, final): received 1 0.88 0.27 0.01259 0.635; relieved 1 0.88 0.06 0.00013 0.485; receive 2 0.75 0.07 0.00019 0.454; reviewed 2 0.75 0.18 0.00385 0.445; recited 2 0.75 0.09 0.00044 0.442; revived 2 0.75 0.06 0.00014 0.432

language model's own top guesses: bought (0.08), paid (0.07), took (0.02), signed (0.02), got (0.02)

Strategy 1:
- Why flagged: 'recieved' was flagged because it is not in the lexicon.
- Spelling evidence for 'received': 'received' is 1 edit away from 'recieved' (the adjacent letters 'ie' were swapped (should be 'ei')), a spelling similarity of 0.88; both words have the pronunciation key RSFT.
- Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) 'received' scores 0.527 and the next candidate 'relieved' scores 0.461.

Strategy 2:
- Why flagged: 'recieved' was flagged because it is not in the lexicon.
- Spelling evidence: 'received' is 1 edit away from 'recieved' (the adjacent letters 'ie' were swapped (should be 'ei')), a spelling similarity of 0.88; both words have the pronunciation key RSFT.
- Context evidence: distilbert-base-uncased (masked language model) gives 'received' 27% of the probability shared by the 12 competing words ('relieved' gets 6%). Hiding each context word in turn shows that the words that most favour 'received' over 'relieved' are 'and' (about 2 times), 'the' (about 2 times), 'it' (about 2 times).
- Why 'received' rather than 'relieved': final score 0.635 against 0.485 (lead 0.151). The lead is made up of: spelling similarity +0.000, pronunciation +0.050, word frequency +0.016, fit with the sentence +0.085. The largest part comes from fit with the sentence.
- Counterfactual: 'received' also ranks first when the sentence context is ignored, so the context confirms the choice rather than creating it.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): Also misspelled nearby: 'invoce'. Such words are hidden from the language model, so less context than usual was available.

### 'invoce' (non-word, uncertain) -> income, confidence low

candidates (word, edits, lexical, context, absolute LM probability, final): income 2 0.67 0.51 0.00047 0.548; invoice 1 0.86 0.00 0.00000 0.510; invite 2 0.67 0.25 0.00006 0.486; invoke 1 0.83 0.00 0.00000 0.445; invoices 2 0.75 0.00 0.00000 0.412; induce 2 0.67 0.08 0.00000 0.412

language model's own top guesses: debt (0.05), money (0.05), rent (0.04), price (0.03), mortgage (0.02)

Strategy 1:
- Why flagged: 'invoce' was flagged because it is not in the lexicon.
- Spelling evidence for 'income': 'income' is 2 edits away from 'invoce' ('v' was typed in place of 'c'; 'c' was typed in place of 'm'), a spelling similarity of 0.67.
- Limitation: on spelling evidence alone 'invoice' (0.509) ranks above the recommended 'income' (0.343). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'invoce' was flagged because it is not in the lexicon.
- Spelling evidence: 'income' is 2 edits away from 'invoce' ('v' was typed in place of 'c'; 'c' was typed in place of 'm'), a spelling similarity of 0.67.
- Context evidence: distilbert-base-uncased (masked language model) gives 'income' 51% of the probability shared by the 12 competing words ('invoice' gets 0%). Hiding each context word in turn shows that the words that most favour 'income' over 'invoice' are 'the' (about 27 times), 'payed' (about 13 times), 'it' (about 5 times).
- Why 'income' rather than 'invoice': final score 0.548 against 0.510 (lead 0.038). The lead is made up of: spelling similarity -0.076, pronunciation -0.100, word frequency +0.010, fit with the sentence +0.205. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'invoice' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (low confidence): The original word is KEPT: 'income' is only a suggestion because its lead of 0.038 over the next candidate is below the required 0.04. Also misspelled nearby: 'recieved'. Such words are hidden from the language model, so less context than usual was available. The context score is relative to the listed candidates only. In absolute terms the language model gives 'income' a probability of 0.0005 here; the words it expects most are 'debt', 'money', 'rent'. The intended word may not be among the candidates.

### 'payed' (real-word, corrected) -> played, confidence low

candidates (word, edits, lexical, context, absolute LM probability, final): played 1 0.83 0.94 0.00158 0.830; payed 0 1.00 0.06 0.00000 0.579

language model's own top guesses: received (0.07), signed (0.06), delivered (0.05), read (0.03), accepted (0.02)

Strategy 1:
- Why flagged: 'payed' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'played': 'played' is 1 edit away from 'payed' (the letter 'l' was left out), a spelling similarity of 0.83; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'payed' (0.553) ranks above the recommended 'played' (0.456). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'payed' is a valid dictionary word, but the language model finds 'played' over 1,000 times more likely in this sentence.
- Spelling evidence: 'played' is 1 edit away from 'payed' (the letter 'l' was left out), a spelling similarity of 0.83; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'played' 94% of the probability shared by the 2 competing words ('payed' gets 6%). Hiding each context word in turn shows that the words that most favour 'played' over 'payed' are 'it' (about 3 times), 'day' (about 2 times), 'same' (about 2 times).
- Why 'played' rather than 'payed': final score 0.830 against 0.579 (lead 0.252). The lead is made up of: spelling similarity -0.067, pronunciation -0.050, word frequency +0.020, fit with the sentence +0.349. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'payed' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (low confidence): Also misspelled nearby: 'invoce'. Such words are hidden from the language model, so less context than usual was available. The context score is relative to the listed candidates only. In absolute terms the language model gives 'played' a probability of 0.0016 here; the words it expects most are 'received', 'signed', 'delivered'. The intended word may not be among the candidates.

## F3 (from B18)

- input:    The mn arrived late.
- expected: man or men: cannot be determined
- output:   The men arrived late.

### 'mn' (non-word, corrected) -> men, confidence medium

candidates (word, edits, lexical, context, absolute LM probability, final): men 1 0.67 0.43 0.00251 0.617; man 1 0.67 0.22 0.00034 0.534; mon 1 0.67 0.07 0.00001 0.471; min 1 0.67 0.04 0.00000 0.457; mun 1 0.67 0.00 0.00000 0.425; in 1 0.50 0.06 0.00001 0.368

language model's own top guesses: train (0.05), convoy (0.02), police (0.02), ship (0.02), ambulance (0.01)

Strategy 1:
- Why flagged: 'mn' was flagged because it is not in the lexicon.
- Spelling evidence for 'men': 'men' is 1 edit away from 'mn' (the letter 'e' was left out), a spelling similarity of 0.67; both words have the pronunciation key MN.
- Limitation: on spelling evidence alone 'man' (0.446) ranks above the recommended 'men' (0.446). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'mn' was flagged because it is not in the lexicon.
- Spelling evidence: 'men' is 1 edit away from 'mn' (the letter 'e' was left out), a spelling similarity of 0.67; both words have the pronunciation key MN.
- Context evidence: distilbert-base-uncased (masked language model) gives 'men' 43% of the probability shared by the 10 competing words ('man' gets 22%). Hiding each context word in turn shows that the words that most favour 'men' over 'man' are 'arrived' (about 6 times).
- Why 'men' rather than 'man': final score 0.617 against 0.534 (lead 0.083). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency -0.000, fit with the sentence +0.083. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'man' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): The context score is relative to the listed candidates only. In absolute terms the language model gives 'men' a probability of 0.0025 here; the words it expects most are 'train', 'convoy', 'police'. The intended word may not be among the candidates.

## F4 (from B16)

- input:    He picked up the pn.
- expected: pen, pan or pin: cannot be determined
- output:   He picked up the pen.

### 'pn' (non-word, corrected) -> pen, confidence low

candidates (word, edits, lexical, context, absolute LM probability, final): pen 1 0.67 0.39 0.00346 0.542; pin 1 0.67 0.19 0.00040 0.464; pan 1 0.67 0.12 0.00011 0.437; pun 1 0.67 0.02 0.00000 0.383; pwn 1 0.67 0.00 0.00000 0.369; in 1 0.50 0.04 0.00000 0.362

language model's own top guesses: phone (0.22), receiver (0.05), camera (0.02), keys (0.02), binoculars (0.02)

Strategy 1:
- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence for 'pen': 'pen' is 1 edit away from 'pn' (the letter 'e' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'pin' (0.388) ranks above the recommended 'pen' (0.386). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence: 'pen' is 1 edit away from 'pn' (the letter 'e' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'pen' 39% of the probability shared by the 11 competing words ('pin' gets 19%). Hiding each context word in turn shows that the words that most favour 'pen' over 'pin' are 'up' (about 7 times).
- Why 'pen' rather than 'pin': final score 0.542 against 0.464 (lead 0.078). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency -0.002, fit with the sentence +0.080. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'pin' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (low confidence): The lead over the next candidate (0.078) is less than twice the required 0.04; treat the correction as probable, not certain. The context score is relative to the listed candidates only. In absolute terms the language model gives 'pen' a probability of 0.0035 here; the words it expects most are 'phone', 'receiver', 'camera'. The intended word may not be among the candidates.

## F5 (from B11)

- input:    Please right your name at the top of the page.
- expected: Please write your name at the top of the page.
- output:   Please right your name at the top of the page.

No word was flagged, so no explanation was produced.

## F6 (from B12)

- input:    The bride walked slowly down the isle.
- expected: The bride walked slowly down the aisle.
- output:   The bride walked slowly down the isle.

No word was flagged, so no explanation was produced.

## F7 (from extra)

- input:    Their going to the library after lunch.
- expected: They're going to the library after lunch.
- output:   Their going to the library after lunch.

No word was flagged, so no explanation was produced.

## F8 (from A10)

- input:    We walked along the beach and swam in the see.
- expected: We walked along the beach and swam in the sea.
- output:   We walked along the beach and swam in the see.

### 'see' (real-word, uncertain) -> sea, confidence low

candidates (word, edits, lexical, context, absolute LM probability, final): sea 1 0.67 0.45 0.00140 0.623; see 0 1.00 0.05 0.00000 0.604; seen 1 0.75 0.03 0.00000 0.436; seek 1 0.75 0.04 0.00000 0.436; seem 1 0.75 0.02 0.00000 0.433; lee 1 0.67 0.10 0.00002 0.432

language model's own top guesses: water (0.17), surf (0.12), sand (0.09), waves (0.09), moonlight (0.08)

Strategy 1:
- Why flagged: 'see' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'sea': 'sea' is 1 edit away from 'see' ('e' was typed in place of 'a'), a spelling similarity of 0.67; both words have the pronunciation key S.
- Limitation: on spelling evidence alone 'see' (0.585) ranks above the recommended 'sea' (0.442). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'see' is a valid dictionary word, but the language model finds 'sea' about 933 times more likely in this sentence.
- Spelling evidence: 'sea' is 1 edit away from 'see' ('e' was typed in place of 'a'), a spelling similarity of 0.67; both words have the pronunciation key S.
- Context evidence: distilbert-base-uncased (masked language model) gives 'sea' 45% of the probability shared by the 13 competing words ('see' gets 5%). Hiding each context word in turn shows that the words that most favour 'sea' over 'see' are 'the' (about 7 times), 'in' (about 2 times), 'swam' (about 1 times).
- Why 'sea' rather than 'see': final score 0.623 against 0.604 (lead 0.020). The lead is made up of: spelling similarity -0.133, pronunciation +0.000, word frequency -0.010, fit with the sentence +0.163. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'see' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (low confidence): The original word is KEPT: the language model prefers 'sea' by a factor of about 933, and a correctly spelled word is changed only when that factor is at least 20 and the final-score lead is at least 0.10 (here 0.020). The context score is relative to the listed candidates only. In absolute terms the language model gives 'sea' a probability of 0.0014 here; the words it expects most are 'water', 'surf', 'sand'. The intended word may not be among the candidates.

## F9 (from extra)

- input:    The new intern Londn office opened in March.
- expected: London (misspelled proper noun)
- output:   The new intern Londn office opened in March.

No word was flagged, so no explanation was produced.

Retained: 'Londn' was left unchanged because it is capitalised in the middle of a sentence, which marks a proper noun; the closest dictionary word 'london' scored 0.58, below the 0.75 required to overrule a capitalised word.

## F10 (from extra)

- input:    I think alot about the future.
- expected: a lot (needs a word split)
- output:   I think alot about the future.

### 'alot' (non-word, uncertain) -> not, confidence low

candidates (word, edits, lexical, context, absolute LM probability, final): not 2 0.50 0.66 0.00895 0.553; lot 1 0.75 0.24 0.00043 0.523; alt 1 0.75 0.02 0.00000 0.477; allot 1 0.80 0.01 0.00000 0.476; alto 1 0.75 0.01 0.00000 0.469; plot 1 0.75 0.04 0.00000 0.437

language model's own top guesses: nothing (0.09), badly (0.05), desperately (0.05), more (0.04), strongly (0.04)

Strategy 1:
- Why flagged: 'alot' was flagged because it is not in the lexicon.
- Spelling evidence for 'not': 'not' is 2 edits away from 'alot' (an extra 'a' was typed; 'l' was typed in place of 'n'), a spelling similarity of 0.50.
- Limitation: on spelling evidence alone 'allot' (0.474) ranks above the recommended 'not' (0.291). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'alot' was flagged because it is not in the lexicon.
- Spelling evidence: 'not' is 2 edits away from 'alot' (an extra 'a' was typed; 'l' was typed in place of 'n'), a spelling similarity of 0.50.
- Context evidence: distilbert-base-uncased (masked language model) gives 'not' 66% of the probability shared by the 12 competing words ('lot' gets 24%).
- Why 'not' rather than 'lot': final score 0.553 against 0.523 (lead 0.030). The lead is made up of: spelling similarity -0.100, pronunciation -0.050, word frequency +0.013, fit with the sentence +0.167. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'allot' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (low confidence): The original word is KEPT: 'not' is only a suggestion because its lead of 0.030 over the next candidate is below the required 0.04. No single context word clearly separates 'not' from 'lot'; the choice rests mainly on spelling and word frequency. The context score is relative to the listed candidates only. In absolute terms the language model gives 'not' a probability of 0.0089 here; the words it expects most are 'nothing', 'badly', 'desperately'. The intended word may not be among the candidates.

