# Contextual perturbation experiment

## P1: target word 'bak'

**Context A:** She went to the bak to deposit her salary.  
expected: bank; decision: corrected; top candidate: bank; output: bank; CORRECT  
ranking (word, lexical, context, final): [('bank', 0.75, 0.64, 0.684), ('back', 0.75, 0.06, 0.506), ('bar', 0.67, 0.18, 0.466), ('bake', 0.75, 0.0, 0.464)]

Strategy 1:
- Why flagged: 'bak' was flagged because it is not in the lexicon.
- Spelling evidence for 'bank': 'bank' is 1 edit away from 'bak' (the letter 'n' was left out), a spelling similarity of 0.75; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'back' (0.484) ranks above the recommended 'bank' (0.427). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'bak' was flagged because it is not in the lexicon.
- Spelling evidence: 'bank' is 1 edit away from 'bak' (the letter 'n' was left out), a spelling similarity of 0.75; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'bank' 64% of the probability shared by the 12 competing words ('back' gets 6%). Hiding each context word in turn shows that the words that most favour 'bank' over 'back' are 'the' (about 60 times), 'salary' (about 20 times), 'to' (about 6 times).
- Why 'bank' rather than 'back': final score 0.684 against 0.506 (lead 0.178). The lead is made up of: spelling similarity +0.000, pronunciation -0.050, word frequency -0.007, fit with the sentence +0.235. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'back' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

**Context B:** He came bak home late last night.  
expected: back; decision: corrected; top candidate: back; output: back; CORRECT  
ranking (word, lexical, context, final): [('back', 0.75, 0.91, 0.849), ('bake', 0.75, 0.0, 0.465), ('bag', 0.67, 0.01, 0.443), ('bank', 0.75, 0.02, 0.434)]

Strategy 1:
- Why flagged: 'bak' was flagged because it is not in the lexicon.
- Spelling evidence for 'back': 'back' is 1 edit away from 'bak' (the letter 'c' was left out), a spelling similarity of 0.75; both words have the pronunciation key BK.
- Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) 'back' scores 0.484 and the next candidate 'bake' scores 0.463.

Strategy 2:
- Why flagged: 'bak' was flagged because it is not in the lexicon.
- Spelling evidence: 'back' is 1 edit away from 'bak' (the letter 'c' was left out), a spelling similarity of 0.75; both words have the pronunciation key BK.
- Context evidence: distilbert-base-uncased (masked language model) gives 'back' 91% of the probability shared by the 12 competing words ('bake' gets 0%). Hiding each context word in turn shows that the words that most favour 'back' over 'bake' are 'came' (about 431 times), 'He' (about 4 times).
- Why 'back' rather than 'bake': final score 0.849 against 0.465 (lead 0.385). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency +0.020, fit with the sentence +0.364. The largest part comes from fit with the sentence.
- Counterfactual: 'back' also ranks first when the sentence context is ignored, so the context confirms the choice rather than creating it.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

Recommendation changed with context: True. Strategy 1 explanation changed: True. Strategy 2 explanation changed: True.

## P2: target word 'pn'

**Context A:** She wrote the letter with a blue pn.  
expected: pen; decision: corrected; top candidate: pen; output: pen; CORRECT  
ranking (word, lexical, context, final): [('pen', 0.67, 0.53, 0.6), ('pin', 0.67, 0.11, 0.431), ('pan', 0.67, 0.05, 0.407), ('pun', 0.67, 0.05, 0.396)]

Strategy 1:
- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence for 'pen': 'pen' is 1 edit away from 'pn' (the letter 'e' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'pin' (0.388) ranks above the recommended 'pen' (0.386). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence: 'pen' is 1 edit away from 'pn' (the letter 'e' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'pen' 53% of the probability shared by the 11 competing words ('pin' gets 11%). Hiding each context word in turn shows that the words that most favour 'pen' over 'pin' are 'wrote' (about 11 times), 'She' (about 2 times), 'the' (about 2 times).
- Why 'pen' rather than 'pin': final score 0.600 against 0.431 (lead 0.170). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency -0.002, fit with the sentence +0.171. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'pin' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

**Context B:** He fried the eggs in a hot pn.  
expected: pan; decision: corrected; top candidate: pan; output: pan; CORRECT  
ranking (word, lexical, context, final): [('pan', 0.67, 0.76, 0.692), ('pen', 0.67, 0.11, 0.429), ('pin', 0.67, 0.04, 0.404), ('pun', 0.67, 0.03, 0.387)]

Strategy 1:
- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence for 'pan': 'pan' is 1 edit away from 'pn' (the letter 'a' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'pin' (0.388) ranks above the recommended 'pan' (0.387). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'pn' was flagged because it is not in the lexicon.
- Spelling evidence: 'pan' is 1 edit away from 'pn' (the letter 'a' was left out), a spelling similarity of 0.67; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'pan' 76% of the probability shared by the 11 competing words ('pen' gets 11%). Hiding each context word in turn shows that the words that most favour 'pan' over 'pen' are 'fried' (about 13 times), 'in' (about 5 times), 'eggs' (about 3 times).
- Why 'pan' rather than 'pen': final score 0.692 against 0.429 (lead 0.263). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency +0.001, fit with the sentence +0.262. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'pin' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

Recommendation changed with context: True. Strategy 1 explanation changed: True. Strategy 2 explanation changed: True.

## P3: target word 'bech'

**Context A:** The children built sandcastles on the bech.  
expected: beach; decision: corrected; top candidate: beach; output: beach; CORRECT  
ranking (word, lexical, context, final): [('beach', 0.8, 0.9, 0.858), ('beech', 0.8, 0.01, 0.484), ('bach', 0.75, 0.01, 0.468), ('bench', 0.8, 0.04, 0.454)]

Strategy 1:
- Why flagged: 'bech' was flagged because it is not in the lexicon.
- Spelling evidence for 'beach': 'beach' is 1 edit away from 'bech' (the letter 'a' was left out), a spelling similarity of 0.80; both words have the pronunciation key BX.
- Why this candidate: on spelling evidence alone (similarity, pronunciation, frequency) 'beach' scores 0.497 and the next candidate 'beech' scores 0.481.
- Limitation: the two candidates are practically tied on spelling (gap 0.016), so spelling evidence cannot say which one was intended.

Strategy 2:
- Why flagged: 'bech' was flagged because it is not in the lexicon.
- Spelling evidence: 'beach' is 1 edit away from 'bech' (the letter 'a' was left out), a spelling similarity of 0.80; both words have the pronunciation key BX.
- Context evidence: distilbert-base-uncased (masked language model) gives 'beach' 90% of the probability shared by the 12 competing words ('beech' gets 1%). Hiding each context word in turn shows that the words that most favour 'beach' over 'beech' are 'sandcastles' (about 330 times), 'the' (about 79 times), 'on' (about 40 times).
- Why 'beach' rather than 'beech': final score 0.858 against 0.484 (lead 0.373). The lead is made up of: spelling similarity +0.000, pronunciation +0.000, word frequency +0.016, fit with the sentence +0.357. The largest part comes from fit with the sentence.
- Counterfactual: 'beach' also ranks first when the sentence context is ignored, so the context confirms the choice rather than creating it.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

**Context B:** The old man sat on a wooden bech in the park.  
expected: bench; decision: corrected; top candidate: bench; output: bench; CORRECT  
ranking (word, lexical, context, final): [('bench', 0.8, 0.95, 0.819), ('beach', 0.8, 0.03, 0.508), ('beech', 0.8, 0.01, 0.487), ('bach', 0.75, 0.0, 0.465)]

Strategy 1:
- Why flagged: 'bech' was flagged because it is not in the lexicon.
- Spelling evidence for 'bench': 'bench' is 1 edit away from 'bech' (the letter 'n' was left out), a spelling similarity of 0.80; the pronunciation keys are close.
- Limitation: on spelling evidence alone 'beach' (0.497) ranks above the recommended 'bench' (0.437). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'bech' was flagged because it is not in the lexicon.
- Spelling evidence: 'bench' is 1 edit away from 'bech' (the letter 'n' was left out), a spelling similarity of 0.80; the pronunciation keys are close.
- Context evidence: distilbert-base-uncased (masked language model) gives 'bench' 95% of the probability shared by the 12 competing words ('beach' gets 3%). Hiding each context word in turn shows that the words that most favour 'bench' over 'beach' are 'sat' (about 10 times), 'man' (about 10 times), 'wooden' (about 7 times).
- Why 'bench' rather than 'beach': final score 0.819 against 0.508 (lead 0.311). The lead is made up of: spelling similarity +0.000, pronunciation -0.050, word frequency -0.010, fit with the sentence +0.371. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'beach' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

Recommendation changed with context: True. Strategy 1 explanation changed: True. Strategy 2 explanation changed: True.

## P4: target word 'peace'

**Context A:** I would like a peace of cake.  
expected: piece; decision: corrected; top candidate: piece; output: piece; CORRECT  
ranking (word, lexical, context, final): [('piece', 0.6, 0.91, 0.777), ('peace', 1.0, 0.02, 0.582), ('pace', 0.8, 0.01, 0.491), ('place', 0.8, 0.05, 0.469)]

Strategy 1:
- Why flagged: 'peace' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'piece': 'piece' is 2 edits away from 'peace' ('e' was typed in place of 'i'; 'a' was typed in place of 'e'), a spelling similarity of 0.60; both words have the pronunciation key PS.
- Limitation: on spelling evidence alone 'peace' (0.574) ranks above the recommended 'piece' (0.414). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'peace' is a valid dictionary word, but the language model finds 'piece' over 1,000 times more likely in this sentence.
- Spelling evidence: 'piece' is 2 edits away from 'peace' ('e' was typed in place of 'i'; 'a' was typed in place of 'e'), a spelling similarity of 0.60; both words have the pronunciation key PS.
- Context evidence: distilbert-base-uncased (masked language model) gives 'piece' 91% of the probability shared by the 5 competing words ('peace' gets 2%). Hiding each context word in turn shows that the words that most favour 'piece' over 'peace' are 'of' (over 1,000 times), 'cake' (about 468 times), 'a' (about 19 times).
- Why 'piece' rather than 'peace': final score 0.777 against 0.582 (lead 0.196). The lead is made up of: spelling similarity -0.160, pronunciation +0.000, word frequency -0.000, fit with the sentence +0.356. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'peace' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): The lead over the next candidate (0.196) is less than twice the required 0.10; treat the correction as probable, not certain.

**Context B:** The two countries signed a peace agreement.  
expected: peace; decision: not flagged; top candidate: peace; output: peace; CORRECT  
ranking (word, lexical, context, final): []

Recommendation changed with context: True. Strategy 1 explanation changed: True. Strategy 2 explanation changed: True.

## P5: target word 'form'

**Context A:** The parcel came form Mumbai yesterday.  
expected: from; decision: corrected; top candidate: from; output: from; CORRECT  
ranking (word, lexical, context, final): [('from', 0.75, 0.85, 0.832), ('form', 1.0, 0.02, 0.589), ('forum', 0.8, 0.0, 0.502), ('for', 0.75, 0.09, 0.48)]

Strategy 1:
- Why flagged: 'form' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'from': 'from' is 1 edit away from 'form' (the adjacent letters 'or' were swapped (should be 'ro')), a spelling similarity of 0.75; both words have the pronunciation key FRM.
- Limitation: on spelling evidence alone 'form' (0.580) ranks above the recommended 'from' (0.490). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'form' is a valid dictionary word, but the language model finds 'from' over 1,000 times more likely in this sentence.
- Spelling evidence: 'from' is 1 edit away from 'form' (the adjacent letters 'or' were swapped (should be 'ro')), a spelling similarity of 0.75; both words have the pronunciation key FRM.
- Context evidence: distilbert-base-uncased (masked language model) gives 'from' 85% of the probability shared by the 12 competing words ('form' gets 2%). Hiding each context word in turn shows that the words that most favour 'from' over 'form' are 'Mumbai' (about 64 times), 'came' (about 9 times), 'yesterday' (about 9 times).
- Why 'from' rather than 'form': final score 0.832 against 0.589 (lead 0.243). The lead is made up of: spelling similarity -0.100, pronunciation +0.000, word frequency +0.010, fit with the sentence +0.333. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'form' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

**Context B:** Please fill in the form carefully.  
expected: form; decision: not flagged; top candidate: form; output: form; CORRECT  
ranking (word, lexical, context, final): []

Recommendation changed with context: True. Strategy 1 explanation changed: True. Strategy 2 explanation changed: True.

## P6: target word 'desert'

**Context A:** We ate chocolate ice cream for desert.  
expected: dessert; decision: corrected; top candidate: dessert; output: dessert; CORRECT  
ranking (word, lexical, context, final): [('dessert', 0.86, 0.98, 0.901), ('desert', 1.0, 0.02, 0.576)]

Strategy 1:
- Why flagged: 'desert' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'dessert': 'dessert' is 1 edit away from 'desert' (the letter 's' was left out), a spelling similarity of 0.86; both words have the pronunciation key TSRT.
- Limitation: on spelling evidence alone 'desert' (0.569) ranks above the recommended 'dessert' (0.507). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'desert' is a valid dictionary word, but the language model finds 'dessert' over 1,000 times more likely in this sentence.
- Spelling evidence: 'dessert' is 1 edit away from 'desert' (the letter 's' was left out), a spelling similarity of 0.86; both words have the pronunciation key TSRT.
- Context evidence: distilbert-base-uncased (masked language model) gives 'dessert' 98% of the probability shared by the 2 competing words ('desert' gets 2%). Hiding each context word in turn shows that the words that most favour 'dessert' over 'desert' are 'for' (about 139 times), 'ate' (about 6 times), 'We' (about 3 times).
- Why 'dessert' rather than 'desert': final score 0.901 against 0.576 (lead 0.325). The lead is made up of: spelling similarity -0.057, pronunciation +0.000, word frequency -0.005, fit with the sentence +0.387. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'desert' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (high confidence): the best candidate is clearly ahead on the combined evidence and the context supports it.

**Context B:** Camels can survive for weeks in the desert.  
expected: desert; decision: not flagged; top candidate: desert; output: desert; CORRECT  
ranking (word, lexical, context, final): []

Recommendation changed with context: True. Strategy 1 explanation changed: True. Strategy 2 explanation changed: True.

## P7: target word 'there'

**Context A:** The children forgot there bags at school.  
expected: their; decision: corrected; top candidate: their; output: their; CORRECT  
ranking (word, lexical, context, final): [('their', 0.6, 0.77, 0.732), ('there', 1.0, 0.02, 0.594), ('three', 0.8, 0.05, 0.522), ('these', 0.8, 0.11, 0.498)]

Strategy 1:
- Why flagged: 'there' is spelled correctly, so spelling evidence alone gives no reason to flag it.
- Spelling evidence for 'their': 'their' is 2 edits away from 'there' ('r' was typed in place of 'i'; 'e' was typed in place of 'r'), a spelling similarity of 0.60; both words have the pronunciation key 0R.
- Limitation: on spelling evidence alone 'there' (0.585) ranks above the recommended 'their' (0.426). Spelling evidence therefore does NOT account for this recommendation.

Strategy 2:
- Why flagged: 'there' is a valid dictionary word, but the language model finds 'their' over 1,000 times more likely in this sentence.
- Spelling evidence: 'their' is 2 edits away from 'there' ('r' was typed in place of 'i'; 'e' was typed in place of 'r'), a spelling similarity of 0.60; both words have the pronunciation key 0R.
- Context evidence: distilbert-base-uncased (masked language model) gives 'their' 77% of the probability shared by the 9 competing words ('there' gets 2%). Hiding each context word in turn shows that the words that most favour 'their' over 'there' are 'at' (about 98 times), 'bags' (about 34 times), 'children' (about 6 times).
- Why 'their' rather than 'there': final score 0.732 against 0.594 (lead 0.138). The lead is made up of: spelling similarity -0.160, pronunciation +0.000, word frequency +0.000, fit with the sentence +0.297. The largest part comes from fit with the sentence.
- Counterfactual: if the sentence context were ignored, 'there' would have ranked first. The recommendation exists because of the context.
- Ranking formula: final = 0.40 x spelling similarity + 0.10 x pronunciation + 0.10 x word frequency + 0.40 x fit with the sentence.
- Uncertainty (medium confidence): The lead over the next candidate (0.138) is less than twice the required 0.10; treat the correction as probable, not certain.

**Context B:** I have never been there before.  
expected: there; decision: not flagged; top candidate: there; output: there; CORRECT  
ranking (word, lexical, context, final): []

Recommendation changed with context: True. Strategy 1 explanation changed: True. Strategy 2 explanation changed: True.

