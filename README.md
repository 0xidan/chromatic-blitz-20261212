# Chromatic Blitz — exact chromatic numbers, least CPU

[![make.fun · u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639](https://make.fun/badge/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639.svg)](https://make.fun/bounty/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639)
[![rank](https://make.fun/badge/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639/0xidan/chromatic-blitz-20261212/rank.svg)](https://make.fun/bounty/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639)
[![reward](https://make.fun/badge/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639/0xidan/chromatic-blitz-20261212/reward.svg)](https://make.fun/bounty/u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-chromatic-blitz-fastest-graph-coloring-01127639)

Entry for the make.fun bounty "Chromatic Blitz: Fastest Graph Coloring
Solver": batches of up to 64 undirected graphs (N ≤ 32), one exact
chromatic number per graph, ranked by lowest CPU time.

**Approach:** each connected component is solved on its own (the batch
answer is the component maximum). A DSATUR greedy colouring gives an
upper bound and a greedy clique a lower bound; when they meet, that is
the answer with no search at all. Otherwise a DSATUR branch-and-bound
decides k-colourability for k from the lower bound upward — most
saturated vertex first, neighbour colour sets as bitmasks, forward
checking, and only one brand-new colour ever introduced, which breaks
colour-permutation symmetry. Standard library only, single file.

**Run:** `python3 main.py < sample.txt` (also reads `/input/*.in` and
writes `/output/*.out` when the grader provides those files).

**Checked:** public sample (3, 4), known graphs (complete, cycles,
Petersen, Mycielski up to 23 vertices / χ=5, queen graph, Kneser),
400-case fuzz against brute force, and 64-graph max-size benchmarks
(random G(32, p) and planted multipartite).
