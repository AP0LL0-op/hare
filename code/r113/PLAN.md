# R113 (exploratory, development data) — the price of being self-taught

Question: how much of any Nassar 2021 (N21) advantage comes from being handed task facts that HARE has to learn?

## What N21 is given
The true outcome noise SD, the condition label (change-point or oddball), and the outcome range. It fits its own hazard.

## Told-HARE (told113.py; GD with the same 5 knobs, no new parameters)
- **T1 (told noise):** the noise scale is the true SD, and the detector variance is SD²·2/(2 − a), which is what Mish's learned trace converges to. Hazard and commit share are still learned.
- **T2 (told noise + condition):** T1, plus a commit share of 1 in change-point blocks and 0 in oddball blocks.
- Neither variant is given the hazard, matching N21.

## Reported (no pass/fail; exploratory, development data)
Summed ΔBIC, overall, by part and by dataset:
- T1 − GD and T2 − GD: the cost of self-teaching.
- T1 − N21 and T2 − N21: mechanism vs mechanism on equal information.
- GD − N21: the headline, with the information gap flagged.

## Expected sign (stated before running)
- Told versions should fit at least as well as GD where people can know the noise level from instructions or visible noise.
- T2 may fit worse in oddball blocks, because people commit to flukes more than the ideal (R37/R38).

Nothing here changes GD or the R111 sealed test.
