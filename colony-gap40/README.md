# The 40-minute level with outlines

A probe with no pass mark. Same real films and rules as `../colony-gap`, on which Fable scored 1, but with a picture every 40 minutes and all five colonies.

| Film | Reference method | Rescale and take the nearest cell |
|---|---|---|
| film_1 (folder 00) | 56% | 19% |
| film_2 (01) | 38% | 11% |
| film_3 (03) | 26% | 4% |
| film_4 (04) | 48% | 12% |
| film_5 (02) | 21% | 7% |

`solve.py` is the unchanged method from `../colony-gap`, set to 40 minutes. A fair pass mark needs a method, other than the model being tested, that reaches it.

**Ceiling check** (`ceiling.py`, a scratch test that needs the raw human tracks). Told the true local motion of the neighbours, the same method links 91 to 97% of cells right in the first step
but 65 to 82% in the last. Chained over five steps that is roughly 30 to 55%, close to what it gets without help. So its limit is telling neighbouring cells apart, not finding the motion.

    ./run.sh build && ./run.sh one H1

**Result (Fable 5.2, run H1, incomplete: stopped by the 3-hour limit).** Its saved interim answer has 82.5, 85.3, 62.6, 81.7 and 40.1% right, 19 to 47 points above the reference method.
No pass mark can be set, because nothing but Fable reaches these shares. The ceiling check above therefore describes the reference method and not the level itself.
