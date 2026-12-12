# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Birch Bryant
# Part of TNorm-linux (https://github.com/birbryant/TNorm-linux),
# a Regina 7 port of William Worden's tnorm (GPL-3.0).
"""Enumeration of admissible transversely oriented quad (qtons) surfaces.

All backends return the same set: the admissible extremal rays (``vertex``)
or the admissible Hilbert basis (``fundamental``) of the cone
    { x in R^{6n} : x >= 0, M x = 0 }
where M is the oriented quad matching matrix.  Each is a list of tuples of
Python ints, scaled to be primitive, sorted lexicographically (so output is
deterministic and comparable between backends; note that Regina 6 used
its own, unsorted, order).

Backend
--------
``regina``    Regina 7's C++ double description method
              (``regina.DoubleDescription``) with admissibility imposed as
              validity constraints during the enumeration.  This is the
              same algorithm Regina 6 ran for NS_ORIENTED_QUAD / NS_VERTEX.
"""

import time

import regina

from tnorm.qtons import equations as eq

BACKENDS = ('auto', 'regina', 'hybrid', 'tree')


def _primitive(v):
    from math import gcd
    g = 0
    for x in v:
        g = gcd(g, x)
    if g > 1:
        v = [x // g for x in v]
    return tuple(v)


def _vecint_to_tuple(v):
    return tuple(v[i].longValue() for i in range(v.size()))


# Regina 7's double description / Hilbert basis

def _enumerate_regina(tri, rows, kind, tracker=None, admissible=True):
    n = tri.size()
    if not rows:
        # no internal edges: every coordinate axis is a ray
        return [tuple(1 if j == i else 0 for j in range(6 * n)) for i in range(6 * n)]
    m = eq.matching_matrix(tri)
    vc = eq.validity_constraints(tri) if admissible else regina.ValidityConstraints(6, tri.size())
    if kind == 'vertex':
        rays = regina.DoubleDescription.enumerate(m, vc, tracker, 0)
    else:
        rays = regina.HilbertDual.enumerate(m, vc, tracker, 0)
    return [_vecint_to_tuple(r) for r in rays]


# Tree search with LP pruning

def _tet_order(tri):
    # Breadth-first order of tetrahedra through face gluings, so that the
    # equations around an edge are completed as early as possible.
    n = tri.size()
    seen, order = set(), []
    for start in range(n):
        if start in seen:
            continue
        queue = [start]
        seen.add(start)
        while queue:
            t = queue.pop(0)
            order.append(t)
            tet = tri.tetrahedron(t)
            for f in range(4):
                adj = tet.adjacentTetrahedron(f)
                if adj is not None and adj.index() not in seen:
                    seen.add(adj.index())
                    queue.append(adj.index())
    return order


class _LP(object):
    # Feasibility of {x >= 0, Mx = 0, x_Z = 0, sum_{i in B_t} x_i >= 1}

    def __init__(self, rows, n6):
        import numpy as np
        from scipy.optimize import linprog
        self.np, self.linprog = np, linprog
        self.A = np.array(rows, dtype=float) if rows else np.zeros((0, n6))
        self.b = np.zeros(len(rows))
        self.n6 = n6
        self.calls = 0

    def feasible(self, zero, blocks):
        np = self.np
        self.calls += 1
        bounds = [(0, 0) if i in zero else (0, None) for i in range(self.n6)]
        if blocks:
            Aub = np.zeros((len(blocks), self.n6))
            for k, blk in enumerate(blocks):
                Aub[k, blk] = -1.0
            bub = -np.ones(len(blocks))
        else:
            Aub, bub = None, None
        res = self.linprog(np.zeros(self.n6), A_ub=Aub, b_ub=bub,
                           A_eq=self.A if len(self.b) else None,
                           b_eq=self.b if len(self.b) else None,
                           bounds=bounds, method='highs')
        return res.status == 0



def enumerate_qtons(tri, kind='vertex', backend='regina', stats=None, admissible=True, **kw):
    # Admissible qtons of ``tri`` (a Regina 7 Triangulation3).

    # ``kind`` is 'vertex' (Regina 6's NS_VERTEX) or 'fundamental'.
    # Returns a sorted list of primitive integer tuples of length 6*size.
    if kind not in ('vertex', 'fundamental'):
        raise ValueError(kind)
    rows = eq.matching_equations(tri)
    t0 = time.perf_counter()
    if backend == 'auto':
        # the hybrid split pays ~0.4 s of process start-up; it wins from
        # around 10 tetrahedra on
        backend = 'hybrid' if (tri.size() >= 10 and admissible) else 'regina'
        if stats is not None:
            stats['backend'] = backend
    if backend == 'regina':
        out = _enumerate_regina(tri, rows, kind, kw.get('tracker'), admissible)
    elif backend == 'hybrid':
        if not admissible:
            raise ValueError("the hybrid backend only enumerates admissible qtons")
        out = _enumerate_hybrid(tri, rows, kind, kw.get('depth'), kw.get('processes'), stats)
    else:
        raise ValueError('unknown backend %r; choose from %s' % (backend, BACKENDS))
    out = sorted(set(_primitive(list(v)) if kind == 'vertex' else tuple(v) for v in out))
    if stats is not None:
        stats['seconds'] = time.perf_counter() - t0
        stats['count'] = len(out)
    for v in out:
        assert eq.check(v, rows) and (eq.is_admissible(v) or not admissible)
    return out

# Hybrid: LP-pruned tree split on the first k tetrahedra, then Regina's
# double description (with admissibility constraints) on each branch.
#
# Each branch fixes, for k tetrahedra, either "no quads" or a single quad
# type that must actually appear.  The branch cone is a coordinate face of
# the full cone, so its extremal rays are exactly the extremal rays of the
# full cone lying in it; every admissible ray lies in exactly one branch.
# Branches are independent, so they run in parallel.

def _branches(tri, rows, depth):
    n = tri.size()
    order = _tet_order(tri)[:depth]
    lp = _LP(rows, 6 * n)
    out = []

    def rec(i, zero, blocks, types):
        if i == len(order):
            out.append(dict(types))
            return
        t = order[i]
        for ty in (None, 0, 1, 2):
            z = set(zero)
            bl = list(blocks)
            for q in range(3):
                if q != ty:
                    z.update((6 * t + 2 * q, 6 * t + 2 * q + 1))
            if ty is not None:
                bl.append([6 * t + 2 * ty, 6 * t + 2 * ty + 1])
            if not bl or lp.feasible(z, bl):
                types[t] = ty
                rec(i + 1, z, bl, types)
                del types[t]

    rec(0, set(), [], {})
    return out, lp.calls


def _branch_rays(args):
    rows, n, types, kind = args
    free = [t for t in range(n) if t not in types]
    typed = [t for t in sorted(types) if types[t] is not None]
    cols = []
    for t in free:
        cols.extend(range(6 * t, 6 * t + 6))
    for t in typed:
        cols.extend((6 * t + 2 * types[t], 6 * t + 2 * types[t] + 1))
    if not cols:
        return []
    sub = []
    for r in rows:
        rr = [r[c] for c in cols]
        if any(rr):
            sub.append(rr)
    k = len(cols)
    if sub:
        m = regina.MatrixInt(len(sub), k)
        for i, rr in enumerate(sub):
            for j, x in enumerate(rr):
                if x:
                    m.set(i, j, x)
        vc = regina.ValidityConstraints(6, len(free))
        for s in eq.local_constraint_sets():
            vc.addLocal(s)
        if kind == 'vertex':
            raw = regina.DoubleDescription.enumerate(m, vc, None, 0)
        else:
            raw = regina.HilbertDual.enumerate(m, vc, None, 0)
        raw = [_vecint_to_tuple(v) for v in raw]
    else:
        raw = [tuple(1 if j == i else 0 for j in range(k)) for i in range(k)]
        raw = [v for v in raw if eq.is_admissible(list(v[:6 * len(free)]) )]
    res = []
    base = 6 * len(free)
    for v in raw:
        # every typed tetrahedron of this branch must be used
        if all(v[base + 2 * j] or v[base + 2 * j + 1] for j in range(len(typed))):
            full = [0] * (6 * n)
            for j, c in enumerate(cols):
                full[c] = v[j]
            res.append(tuple(full))
    return res


def _enumerate_hybrid(tri, rows, kind, depth=None, processes=None, stats=None):
    import os
    n = tri.size()
    if depth is None:
        depth = min(n, 3)
    branches, lp_calls = _branches(tri, rows, depth)
    jobs = [(rows, n, b, kind) for b in branches]
    if processes is None:
        processes = os.cpu_count() or 1
    if processes > 1 and len(jobs) > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(processes) as pool:
            parts = pool.map(_branch_rays, jobs, chunksize=1)
    else:
        parts = [_branch_rays(j) for j in jobs]
    if stats is not None:
        stats.update(depth=depth, branches=len(branches), lp_calls=lp_calls)
    return [v for p in parts for v in p]
