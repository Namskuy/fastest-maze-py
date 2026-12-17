# FUNNEL — Fastest Python 3.13 Maze Shortest-Path Solver

Bismillah. Free campaign, pot $2.01 top 3, deadline 21:00 WIB
21 Dec 2026, no existing entry when checked live this run.
Scoring: 64 hidden mazes in 10 tests, every maze must be exact,
least total CPU wins. Full funnel in work/FUNNEL.md.

Hybrid three-path solver with a measured selector, not one
algorithm: (1) exact monotone DP — shortest path equals Manhattan
distance iff a monotone path exists — row bitset DP with
doubling-shift horizontal propagation, answering open and sparse
mazes in milliseconds; (2) bitset BFS over one Python int, newline
column as wall, reversed when the target is in the second half,
with bounded abort on small frontiers; (3) bidirectional level
BFS over a padded byte grid expanding the smaller frontier for
dense, perfect and corridor mazes. Synthetic suite of hidden
categories: hybrid 594 ms against 1121 ms bidirectional-only;
public practice 25.0 ms against 49.5 ms. Differential tests:
2000 random mazes against reference BFS, 0 differences;
bidirectional 2999 random plus corridor and rooms, 0 differences;
monotone answers all confirmed by BFS.
Antigravity 429 RESOURCE_EXHAUSTED — no verdict claimed; judged
against brief, rules and own benchmarks.
Recovery submit under Dani's go-ahead 00:48 WIB 18 Dec 2026.
