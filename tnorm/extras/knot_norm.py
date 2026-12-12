"""Thurston norm of the generator of H2(M, dM) for a one-cusped M with b1 = 1
(e.g. a knot exterior in a rational homology sphere), from qtons.

tnorm's norm ball is drawn in coordinates of whatever qtons class spans H2
(simplicial homology), which need not be the integral generator.  Here we
normalise every qtons by the integral generator directly: if the qtons S has
total boundary slope k * (homological longitude) in H1(dM), it represents k
times the generator, and gives the upper bound x(gen) <= -chi(S) / |k|.
By Gabai, immersed representatives bound the norm too, so non-admissible
(immersed/branched) qtons can be included.  The minimum over vertex qtons is
the norm when the CTW theorem applies to the triangulation.
"""

from fractions import Fraction


def generator_norm(W):
    """Return (x, index, k, chi) minimising -chi/|k| over the qtons of the
    tnorm TN_wrapper W, or None if no qtons represents a non-zero class."""
    M = W.manifold()
    assert W.num_cusps() == 1 and W.betti_number() == 1
    a, b = (int(c) for c in M.homological_longitude())
    best = None
    for i in range(W.qtons().size()):
        (p, q), = W.H1bdy_slopes(i)
        p, q = int(p), int(q)
        if (p, q) == (0, 0):
            continue
        # (p, q) must be a multiple of the homological longitude
        if a * q - b * p != 0:
            raise ValueError('qtons %d has boundary %s, not a multiple of %s' % (i, (p, q), (a, b)))
        k = Fraction(p, a) if a else Fraction(q, b)
        chi = int(W.euler_char(i))
        x = Fraction(-chi) / abs(k)
        if best is None or x < best[0]:
            best = (x, i, k, chi)
    return best
