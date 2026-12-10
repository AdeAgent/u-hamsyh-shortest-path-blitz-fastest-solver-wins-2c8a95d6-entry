import os

# Shortest Path Blitz solver.
# One file waits in /input, the answers belong in /output under the
# same stem.  Everything below works on plain integers so distances
# past 2**53 stay exact.


def _load_numbers(raw):
    # Big files: swapping the blanks for commas turns the whole text
    # into one JSON array, and the json scanner beats a Python level
    # split/map loop once the token count grows.  Small files keep
    # the plain split route, which has less setup.
    if len(raw) > 30000:
        try:
            import json

            table = bytearray(range(256))
            table[32] = 44
            table[10] = 44
            table[13] = 44
            table[9] = 44
            body = raw.translate(bytes(table)).strip(b",")
            nums = json.loads(b"[" + body + b"]")
            head_n = nums[0]
            head_m = nums[1]
            head_q = nums[2]
            if len(nums) != 3 + 3 * head_m + 2 * head_q:
                raise ValueError("token count mismatch")
            return nums
        except Exception:
            return list(map(int, raw.split()))
    return list(map(int, raw.split()))


def _emit(out_name, text):
    fd = os.open(
        "/output/" + out_name,
        os.O_WRONLY | os.O_CREAT | os.O_TRUNC,
        0o644,
    )
    os.write(fd, text.encode())
    os.close(fd)


def main():
    name = os.listdir("/input")[0]
    if name.endswith(".in"):
        out_name = name[:-3] + ".out"
    else:
        out_name = name + ".out"
    with open("/input/" + name, "rb") as fh:
        raw = fh.read()

    nums = _load_numbers(raw)
    n = nums[0]
    m = nums[1]
    q = nums[2]

    if m == 0:
        # No edges at all: a query only reaches its own start, so
        # every answer is 0 on the diagonal and -1 elsewhere.  This
        # case has its own tight cap, so leave before heapq or any
        # graph structure is even imported or built.
        base = 3
        parts = []
        for idx in range(q):
            s = nums[base + 2 * idx]
            t = nums[base + 2 * idx + 1]
            parts.append("0" if s == t else "-1")
        _emit(out_name, "\n".join(parts) + "\n")
        os._exit(0)

    # Pack each edge into a single int: weight in the high bits,
    # target node in the low sh bits.  One int per edge keeps the
    # adjacency lists small and the inner loop free of tuple work.
    sh = max(1, (n - 1).bit_length())
    mask = (1 << sh) - 1
    adj = [[] for _ in range(n)]
    edge_end = 3 + 3 * m
    starts = nums[3:edge_end:3]
    ends = nums[4:edge_end:3]
    weights = nums[5:edge_end:3]
    for u, v, w in zip(starts, ends, weights):
        adj[u].append((w << sh) | v)

    # Group the queries by their source so one Dijkstra run serves
    # every target asked from that source.  Equal endpoints are
    # settled on the spot.
    ans = [-1] * q
    groups = {}
    pos = edge_end
    for idx in range(q):
        s = nums[pos]
        t = nums[pos + 1]
        pos += 2
        if s == t:
            ans[idx] = 0
        elif s in groups:
            groups[s].append((t, idx))
        else:
            groups[s] = [(t, idx)]

    import gc
    import heapq

    gc.disable()
    heappush = heapq.heappush
    heappop = heapq.heappop
    inf = 1 << 62
    dist = [inf] * n

    for source, pairs in groups.items():
        # tgt[node] holds the answer slots waiting on that node, or
        # None.  A list indexed by node makes the check on pop a
        # single lookup, and remaining counts distinct targets.
        tgt = [None] * n
        remaining = 0
        for t, idx in pairs:
            slot = tgt[t]
            if slot is None:
                tgt[t] = [idx]
                remaining += 1
            else:
                slot.append(idx)

        touched = [source]
        dist[source] = 0
        heap = [source]
        while heap:
            packed = heappop(heap)
            u = packed & mask
            du = packed >> sh
            if du != dist[u]:
                continue
            slot = tgt[u]
            if slot is not None:
                for idx in slot:
                    ans[idx] = du
                tgt[u] = None
                remaining -= 1
                if remaining == 0:
                    break
            for e in adj[u]:
                v = e & mask
                nd = du + (e >> sh)
                if nd < dist[v]:
                    dist[v] = nd
                    touched.append(v)
                    # The heap key wants (nd << sh) | v.  Since e
                    # already carries v low and w high, that key is
                    # (du << sh) + e with no extra shift of nd.
                    heappush(heap, (du << sh) + e)

        # Restore dist for the next source.  A short touched list is
        # cheaper to clear by hand; past half the graph a fresh list
        # wins.
        if len(touched) > n // 2:
            dist = [inf] * n
        else:
            for node in touched:
                dist[node] = inf

    _emit(out_name, "\n".join(map(str, ans)) + "\n")
    os._exit(0)


main()
