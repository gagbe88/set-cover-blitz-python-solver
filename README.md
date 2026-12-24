# set-cover-blitz-python-solver

An entry for the make.fun contest "Set Cover Blitz: Minimum Subsets in Least
CPU" (slug `u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499`). It
spends its effort shrinking the instance before it searches: duplicate and
subset-dominated subsets go, the elements are split into independent groups by
union-find and each group is answered on its own, and a subset that is the only
holder of one of its elements is taken outright and removed with everything it
covers. What is left is decided by iterative deepening on the number of
subsets, branching on the remaining element with the fewest holders, guided by
the subsets of a greedy cover, and pruned by a prefix sum of the largest subset
sizes; a single table records both the budgets it has refuted for an
uncovered-element mask and the budgets it has satisfied, so an element set is
never searched twice at the same or an easier budget.

[![make.fun contest](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![contest rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/gagbe88/set-cover-blitz-python-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![contest reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/gagbe88/set-cover-blitz-python-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
