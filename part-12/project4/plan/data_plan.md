# Data plan

1. **Messages**: `code/shared/messages.jsonl`, 600 made-up messages with the shop's labels.
2. **De-duplicate** as Part 9 did: normalise (lower case, strip punctuation, drop a leading "hi " and a
   trailing "thanks") → 313 exact unique texts become 180.
3. **Templates**: mask order ids, the 8 book titles and 6 countries → 48 templates.
4. **Split by template** (`GroupShuffleSplit(test_size=0.25, random_state=9)`): 133 train / 47 test,
   0 templates in both, so the test measures new wording, not memory.
5. **Hard set**: `code/shared/hard_test_ep10.jsonl`, 42 hand-written messages (7 per label), none of their
   texts or templates in train or test. Scored once at the end; never used to choose anything.
6. **Teacher labels**: send the 133 training messages to the large model with today's prompt and keep its
   label (`results/teacher_labels.jsonl`). Here the large model is the local stub; its replies are
   hand-written example replies, 13 of them wrong or broken on purpose (`plan/teacher_mistakes.yaml`).
   A reply that is not one of the six labels is dropped from training and counted.
7. **Spot check**: compare teacher labels with the shop's own labels; every disagreement goes to a person.
   Measured here: 7 of 133 disagree (1 invalid reply). The student is trained on teacher labels, so it can
   learn these mistakes (risk R1).
8. **Threshold data**: out-of-fold predictions on the 133, grouped by template (Part 9 #20), for the fallback.

Text in training files is made up here; with real customers, remove personal details first (Part 11 #7).
