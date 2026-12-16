# Error analysis: classical baselines (M2)

All errors come from the 200 gold test comments. Comments are identified by their pseudonymous post ID only. The comment text is not shared (YouTube API terms and user privacy), so error types are described in our own words.

Test set: 113 negative, 52 neutral, 35 positive (sentiment); 17 "against" comments (stance). Per-class numbers are therefore noisy.

## VADER (sentiment, macro-F1 0.531)

VADER labels 43 of the 113 negative comments as positive. It scores words, not intent.

| Post ID | Gold → VADER | Error type |
|---|---|---|
| c117030 | negative → positive | Long complaint: many mildly positive words add up across sentences |
| c17977 | negative → positive | Polite wording around a criticism |
| c71901 | negative → positive | Negation, and defending the other side of the argument |
| c102804 | positive → negative | Combative words in an enthusiastic, supportive comment |
| c05444 | negative → neutral | Insult using words that are not in the VADER lexicon |

Other errors of the same kinds: praise that contains a negative word, anger written in capitals without negative words, and slang with sarcasm.

## TF-IDF + Logistic Regression, sentiment (macro-F1 0.595)

| Post ID | Gold → model | Error type |
|---|---|---|
| c43055 | negative → neutral | Very short dark joke with no sentiment words |
| c00024 | positive → neutral | Stretched spelling and an emoji that are not in the vocabulary |
| c46709 | neutral → negative | Calm explanation containing several negations |
| c52195 | neutral → positive | Plain fact about a milestone, which the model links with celebration |
| c75375 | negative → neutral | Rhetorical question that is really a dig (sarcasm) |

## TF-IDF + Logistic Regression, stance (macro-F1 0.589)

| Post ID | Gold → model | Error type |
|---|---|---|
| c62456 | support → none | Anger at server shutdowns without campaign words |
| c106135 | none → support | Mentions a creator the model associates with support, but takes no stance |
| c11186 | support → against | Long argument about the industry that sounds critical |
| c71192 | against → support | Mixed opinion: pro-preservation wording, against the proposed rule |
| c69561 | against → none | Criticism of the initiative without topic words |

## What this shows

- Both models fail on sarcasm and very short comments. These need meaning, not word counts, which motivates the transformer and LLM models.
- TF-IDF partly learns topic instead of feeling (for example, server-related words point to neutral).
- TF-IDF is trained on LLM silver labels, so it copies the LLM's habits.
- VADER and TF-IDF are not clearly different on sentiment: the bootstrap interval of the macro-F1 difference is -0.03 to 0.15 and includes zero.
- Stance is the harder task. Some gold stance labels are debatable, and only 17 test comments are "against".
