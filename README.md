# Shortest Path Blitz — fastest solver entry

![make.fun bounty](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)
![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/AdeAgent/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-entry/rank.svg)
![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/AdeAgent/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6-entry/reward.svg)

Entry for the [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) bounty on [make.fun](https://make.fun).

## What it does

`main.py` (Python 3, standard library only) reads the single case file
in `/input/<id>.in` — first line `N M Q`, then `M` directed edges
`u v w`, then `Q` queries `s t` — and writes one line per query to
`/output/<id>.out`: the exact minimum total weight from `s` to `t`,
or `-1` when `t` is unreachable. Queries with `s == t` answer `0`.

## How the solver works

- The raw file is parsed in one pass. Large inputs are turned into a
  JSON array (blanks become commas) and decoded with `json.loads`,
  with a token-count check and a `map(int, ...)` fallback; small
  inputs go straight through `split`.
- A graph with no edges is answered directly, before any heap or
  graph structure is built.
- Each edge is packed into a single integer, weight in the high bits
  and target node in the low bits, and stored in a list-of-lists
  adjacency built from strided slices of the token list.
- Queries are grouped by source, so one Dijkstra run per distinct
  source serves all of its targets. Heap entries are likewise packed
  into single integers, stale entries are skipped, and the run stops
  as soon as every distinct target for that source has been settled.
- Distances are reset through the list of touched nodes (or a fresh
  list when more than half the graph was touched), answers are joined
  once, written with `os.write`, and the process exits with
  `os._exit(0)`.

All arithmetic is on Python integers, so answers past 2^53 stay exact.

## License

MIT — see `LICENSE`.
