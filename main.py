"""Shortest Path Blitz solver.

Dijkstra once per distinct query source, stopping as soon as every
target asked from that source is settled.  Two queue flavours:
a binary heap of single ints (distance << 15 | node) for general
weights, and a bucket queue keyed by exact distance when the sampled
weights are small (many ties), where distinct distances are few.
"""
from heapq import heappop as _pop, heappush as _push
from os import environ as _env, listdir as _ls, makedirs as _mkdirs
from os.path import basename as _base, join as _join

_BIG = 1 << 62


def _emit(folder, case, answers):
    text = "\n".join(answers) + "\n"
    target = _join(folder, case + ".out")
    try:
        handle = open(target, "w")
    except FileNotFoundError:
        _mkdirs(folder, exist_ok=True)
        handle = open(target, "w")
    with handle:
        handle.write(text)


def _solve():
    src_dir = _env.get("MF_INPUT", "/input")
    dst_dir = _env.get("MF_OUTPUT", "/output")
    picked = None
    for entry in _ls(src_dir):
        if entry.endswith(".in"):
            picked = _join(src_dir, entry)
            break
    if picked is None:
        picked = _join(src_dir, _ls(src_dir)[0])
    case = _base(picked)
    if case.endswith(".in"):
        case = case[:-3]
    with open(picked, "rb") as fh:
        vals = list(map(int, fh.read().split()))
    nodes, edges, queries = vals[0], vals[1], vals[2]

    grouped = {}
    cursor = 3 + 3 * edges
    for pos in range(queries):
        grouped.setdefault(vals[cursor], {}).setdefault(
            vals[cursor + 1], []).append(pos)
        cursor += 2
    answers = ["-1"] * queries

    if edges == 0:
        for origin, targets in grouped.items():
            hits = targets.get(origin)
            if hits is not None:
                for pos in hits:
                    answers[pos] = "0"
        _emit(dst_dir, case, answers)
        return

    graph = [[] for _ in range(nodes)]
    tails = vals[3:3 + 3 * edges:3]
    heads = vals[4:3 + 3 * edges:3]
    costs = vals[5:3 + 3 * edges:3]
    [graph[a].append((b, c)) for a, b, c in zip(tails, heads, costs)]
    del vals, tails, heads
    # Exact for any weights; sampling only chooses the faster queue.
    bucket_mode = max(costs[::32]) <= 64
    del costs
    # Many sources: recycle one distance array, resetting touched
    # nodes.  Few sources: a fresh array beats tracking touches.
    recycle = len(grouped) > 24
    wanted = bytearray(nodes)
    dist = [_BIG] * nodes
    touched = []

    for origin, targets in grouped.items():
        hits = targets.pop(origin, None)
        if hits is not None:
            for pos in hits:
                answers[pos] = "0"
        if not targets:
            continue
        left = len(targets)
        for node in targets:
            wanted[node] = 1
        if recycle:
            touched.append(origin)
        else:
            dist = [_BIG] * nodes
        dist[origin] = 0
        if bucket_mode:
            left = _run_bucket(graph, dist, wanted, targets, answers,
                               origin, left, touched if recycle else None)
        else:
            left = _run_heap(graph, dist, wanted, targets, answers,
                             origin, left, touched if recycle else None)
        if left:
            for node in targets:
                wanted[node] = 0
        if recycle:
            for node in touched:
                dist[node] = _BIG
            touched.clear()
    _emit(dst_dir, case, answers)


def _run_heap(graph, dist, wanted, targets, answers, origin, left, touched):
    # Heap entries pack (distance, node) into one int; nodes < 2**15.
    push, pop = _push, _pop
    heap = [origin]
    while heap:
        key = pop(heap)
        node = key & 32767
        here = key >> 15
        if here != dist[node]:
            continue
        if wanted[node]:
            wanted[node] = 0
            for pos in targets[node]:
                answers[pos] = str(here)
            left -= 1
            if left == 0:
                break
        for nxt, cost in graph[node]:
            cand = here + cost
            prev = dist[nxt]
            if cand < prev:
                if touched is not None and prev == _BIG:
                    touched.append(nxt)
                dist[nxt] = cand
                push(heap, (cand << 15) | nxt)
    return left


def _run_bucket(graph, dist, wanted, targets, answers, origin, left, touched):
    buckets = {0: [origin]}
    keys = [0]
    while keys:
        here = _pop(keys)
        pile = buckets.pop(here, None)
        if pile is None:
            continue
        while pile:
            node = pile.pop()
            if dist[node] != here:
                continue
            if wanted[node]:
                wanted[node] = 0
                for pos in targets[node]:
                    answers[pos] = str(here)
                left -= 1
                if left == 0:
                    break
            for nxt, cost in graph[node]:
                cand = here + cost
                prev = dist[nxt]
                if cand < prev:
                    if touched is not None and prev == _BIG:
                        touched.append(nxt)
                    dist[nxt] = cand
                    pile2 = buckets.get(cand)
                    if pile2 is None:
                        buckets[cand] = [nxt]
                        _push(keys, cand)
                    else:
                        pile2.append(nxt)
        if left == 0:
            break
    return left


_solve()
