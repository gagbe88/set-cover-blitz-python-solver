# set-cover-blitz-python-solver

An entry for the make.fun contest [Set Cover Blitz: Minimum Subsets in Least CPU](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
(`u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499`), written from scratch for this repo. It shrinks the instance before searching: duplicate and contained subsets go,
elements that no subset separates are split into independent groups solved apart, and a
subset that is the only holder of some element is taken outright. Each group is then
decided by asking "can these elements still be covered with at most k subsets?" at a
target that falls from a greedy cover, so the generous targets above the optimum are
answered in one descent and the first target that cannot be met leaves the previous
count as the optimum. A question is a depth-first search on the uncovered bitmask,
branching on the element with the fewest holders, cut by a prefix sum of the biggest
remaining subsets and by a count of elements that no single subset holds together, and
sharing one table of "this mask already failed at budget b" and "this mask already
fitted in budget b" across every question asked of the group.

[![make.fun contest](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![contest rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/gagbe88/set-cover-blitz-python-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![contest reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/gagbe88/set-cover-blitz-python-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Running

The graders run `python3 -P -s main.py`, which reads `/input/<id>.in` and writes
`/output/<id>.out`. Standard input and standard output work too, for a local check:

```
python3 main.py < sample.txt
```
