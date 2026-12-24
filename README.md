# set-cover-blitz-python-solver

An entry for the make.fun contest [Set Cover Blitz: Minimum Subsets in Least CPU](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
(`u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499`), written from scratch for this repo. Rather than minimising inside one
search, it asks a yes/no question over and over: can these elements still be covered
with at most b subsets? The count starts at a greedy cover and falls by one every time
the answer is yes, so the last count that survives is the optimum, and the table of
"mask failed at budget b" is shared by every question asked of one component, which
makes the later, tighter questions cheap. A question is a depth-first search on the
uncovered bitmask with three cuts: an uncovered count that fits in the budget is a yes
at once, a packing of elements that no subset holds two of must fit in the budget, and
the k biggest gains must reach the uncovered count for k subsets to answer yes. Before
all that, presolve removes contained subsets and implied elements, counts forced
subsets and splits the instance into independent components.

[![make.fun contest](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![contest rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/gagbe88/set-cover-blitz-python-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![contest reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/gagbe88/set-cover-blitz-python-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Running

The graders run `python3 -P -s main.py`, which reads `/input/<id>.in` and writes
`/output/<id>.out`. Standard input and standard output work too, for a local check:

```
python3 main.py < sample.txt
```
