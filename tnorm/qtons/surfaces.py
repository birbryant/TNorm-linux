# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Birch Bryant
# Part of TNorm-linux (https://github.com/birbryant/TNorm-linux),
# a Regina 7 port of William Worden's tnorm (GPL-3.0).
"""Lightweight stand-ins for Regina 6's oriented-quad NormalSurface(s).

tnorm's kernel was written against Regina 6 NormalSurface objects in
NS_ORIENTED_QUAD coordinates.  These classes provide the same methods
(orientedQuads, quads, triangulation, name/setName, isCompact, cutAlong,
eulerChar, ...) for vectors produced by
:mod:tnorm.qtons.enumerate.  Anything that does not depend on the
transverse orientation is delegated to a genuine Regina 7 NormalSurface
in quad coordinates (the orientations forgotten).
"""

import regina

from tnorm.qtons import equations as eq
from tnorm.qtons.enumerate import enumerate_qtons


class QtonsSurface(object):
    def __init__(self, tri, vec, name=''):
        self._tri = tri
        self._vec = tuple(int(x) for x in vec)
        self._name = name
        self._unoriented = None

    # oriented data
    def vector(self):
        return self._vec

    def orientedQuads(self, tet, quad_type, orientation):
        return self._vec[eq.coord_index(int(tet), int(quad_type), bool(orientation))]

    def quads(self, tet, quad_type):
        i = 6 * int(tet) + 2 * int(quad_type)
        return self._vec[i] + self._vec[i + 1]

    def triangulation(self):
        return self._tri

    def name(self):
        return self._name

    def setName(self, name):
        self._name = name

    # unoriented data, uses Regina 7
    def unoriented(self):
        """The underlying (unoriented) Regina 7 NormalSurface."""
        if self._unoriented is None:
            self._unoriented = regina.NormalSurface(
                self._tri, regina.NormalCoords.Quad, eq.unoriented(self._vec))
        return self._unoriented

    def __getattr__(self, attr):
        # isCompact, cutAlong, eulerChar, isOrientable, isConnected, ...
        if attr.startswith('_'):
            raise AttributeError(attr)
        return getattr(self.unoriented(), attr)

    def __repr__(self):
        return 'QtonsSurface(%s, %r)' % (self._name, self._vec)


class QtonsList(object):
    # the list of qtons

    def __init__(self, tri, kind='vertex', backend='regina', vectors=None, admissible=True, **kw):
        self._tri = tri
        self.stats = {}
        if vectors is None:
            vectors = enumerate_qtons(tri, kind, backend, self.stats, admissible, **kw)
        self._surfaces = [QtonsSurface(tri, v, str(i)) for i, v in enumerate(vectors)]
        self.kind, self.backend = kind, backend

    def size(self):
        return len(self._surfaces)

    def surface(self, i):
        return self._surfaces[int(i)]

    def triangulation(self):
        return self._tri

    def __len__(self):
        return len(self._surfaces)

    def __iter__(self):
        return iter(self._surfaces)
