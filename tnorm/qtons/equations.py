# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Birch Bryant
# Part of TNorm-linux (https://github.com/birbryant/TNorm-linux),
# a Regina 7 port of William Worden's tnorm (GPL-3.0).
# Oriented quad matching equations and admissibility constraints ported from
# Regina 6.0.1, engine/surfaces/nsvectororientedquad.cpp, (C) Ben Burton,
# GPL-2.0-or-later.

"""Transversely oriented quad (qtons) coordinates on Regina 7 triangulations.

Regina 7 removed the coordinate system NS_ORIENTED_QUAD that tnorm used
through Regina 6.  This module rebuilds it, following Regina 6.0.1
(engine/surfaces/nsvectororientedquad.cpp) exactly so that vectors are
interchangeable with ones produced by Regina 6:

  There are 6 coordinates per tetrahedron.  Coordinate 6*t + 2*q + o
  counts quads of type q (Regina's quadSeparating numbering) in
  tetrahedron t whose transverse orientation points towards the side
  containing vertex 0 of the tetrahedron (o == 0, Regina's
  orientation=True) or away from it (o == 1).

  For every internal edge there are two matching equations (Cooper-Tillmann-
  Worden).  Fix an end u of the edge.  Going once around the edge, the
  count of normal arcs at the corner u of each face, oriented towards
  u (respectively away from u), must agree from both sides.  Taking
  the difference across the two faces of each tetrahedron eliminates the
  triangle coordinates, leaving the two oriented versions of the usual
  quad matching equation.  Their sum is the unoriented Q-matching equation.

  Admissibility (the "embedded" constraint): in each tetrahedron at most one
  normal quad type is non-zero; both orientations of that type may appear.
  Regina 6 encoded this as the 8 local constraints {a, 2+b, 4+d} with
  a, b, d in {0, 1}, each meaning "at most one of these is non-zero".
"""

import itertools

import regina

COORDS_PER_TET = 6


def coord_index(tet, quad_type, orientation):
    return COORDS_PER_TET * tet + 2 * quad_type + (0 if orientation else 1)


def matching_equations(tri):
    # The oriented quad matching equations of a Regina 7 
    n = tri.size()
    rows = []
    qs = regina.quadSeparating
    for e in tri.edges():
        if e.isBoundary():
            continue
        r0 = [0] * (6 * n)
        r1 = [0] * (6 * n)
        for emb in e.embeddings():
            t = emb.tetrahedron().index()
            p = emb.vertices()
            p0, p2, p3 = p[0], p[2], p[3]
            flip = (p0 == 0 or p2 == 0)
            q = qs[p0][p2]
            r0[6 * t + 2 * q + (0 if flip else 1)] += 1
            r1[6 * t + 2 * q + (1 if flip else 0)] += 1
            flip = (p0 == 0 or p3 == 0)
            q = qs[p0][p3]
            r0[6 * t + 2 * q + (0 if flip else 1)] -= 1
            r1[6 * t + 2 * q + (1 if flip else 0)] -= 1
        rows.append(r0)
        rows.append(r1)
    return rows


def matching_matrix(tri):
    # The matching equations as a regina.MatrixInt
    rows = matching_equations(tri)
    m = regina.MatrixInt(len(rows), 6 * tri.size())
    for i, r in enumerate(rows):
        for j, x in enumerate(r):
            if x:
                m.set(i, j, x)
    return m


def local_constraint_sets():
    # rebuild of Regina 6's embedded constraints, relative to one tetrahedron block
    return [[a, 2 + b, 4 + d] for a, b, d in itertools.product((0, 1), repeat=3)]


def validity_constraints(tri):
    # regina.ValidityConstraints encoding admissibility
    vc = regina.ValidityConstraints(COORDS_PER_TET, tri.size())
    for s in local_constraint_sets():
        vc.addLocal(s)
    return vc


def is_admissible(vec):
    # return True iff at most one quad type per tetrahedron is non-zero
    for t in range(len(vec) // 6):
        used = sum(1 for q in range(3) if vec[6 * t + 2 * q] or vec[6 * t + 2 * q + 1])
        if used > 1:
            return False
    return True


def unoriented(vec):
    return [vec[i] + vec[i + 1] for i in range(0, len(vec), 2)]


def check(vec, rows):
    return all(sum(a * b for a, b in zip(r, vec) if a) == 0 for r in rows)
