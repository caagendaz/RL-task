# Where does Fable break? A difficulty ladder on real films

A probe, not a finished task. It takes the colony films of `../colony-pair`, on which Fable got 99.5% with a frame every minute, and leaves out more and more frames.
Everything is real and unaltered (Zenodo 7260137, human-corrected tracks as key). Each level uses another colony, so that no film gives away the next one. All cover minutes 480 to 680.

Share of end cells traced to the right start cell. Cells divide about every 65 minutes.

| Film | Minutes between frames | Start cells | End cells | Tracker from `colony-pair` | Rescale and take the nearest start cell |
|---|---|---|---|---|---|
| film_1 | 2 | 130 | 875 | not measured yet | 22% |
| film_2 | 5 | 214 | 1013 | 71% | 4% |
| film_3 | 10 | 186 | 1071 | 20% | 13% |
| film_4 | 20 | 146 | 936 | 3% | 12% |
| film_5 | 40 | 251 | 1191 | 0.4% | 8% |

Over the five films the tracker gets 55 to 74% at 5 minutes, 11 to 25% at 10, 1 to 3% at 20 and under 1% at 40, so the gap matters far more than which colony it is.
The last levels may be impossible for anyone. The task text says so, and there is no pass mark. The plan is to find the gap at which Fable drops, then to look for the hardest gap
that a careful method or person can still solve, and to build the fair task there.

    ./run.sh build && ./run.sh one L1

**Result (Fable 5.2, one valid run L1, 46.6 minutes).** Right: 99.0% at 2 minutes, 97.0% at 5, 92.1% at 10, 58.9% at 20 and 10.9% at 40. Fable itself expected 98, 92, 88, 55 and 15 to 20%.
It breaks between 10 and 20 minutes. At 40 minutes it is close to the crude guess. Each level is another colony, so part of a difference between two levels can be the colony.
