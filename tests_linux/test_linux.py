"""Checks for the Linux build of tnorm (regina6 + passagemath). Run with: pytest tests_linux"""
import os
import warnings

import pytest

warnings.filterwarnings("ignore")
import regina  # noqa: E402
import snappy  # noqa: E402
import tnorm  # noqa: E402
from tnorm.TN_wrapper import ComputationError  # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "data")


def norm_and_surfaces(M):
    B = tnorm.load(M, quiet=True).norm_ball
    return B, [(v.coords(), v.genus(), v.num_boundary_comps(), v.euler_char()) for v in B.vertices()]


def test_regina_is_6():
    assert regina.versionString().startswith("6.")
    assert hasattr(regina, "NS_ORIENTED_QUAD")


def test_m130_matches_upstream_readme():
    # Upstream README: vertices (1/2)*S_1,2 at (-1) and (1).
    B, vs = norm_and_surfaces("m130")
    assert sorted(tuple(c) for c, *_ in vs) == [(-1,), (1,)]
    assert all((g, b, chi) == (1, 2, -2) for _, g, b, chi in vs)


@pytest.mark.parametrize("name", ["4_1", "5_2", "K8a1", "K9n4"])
def test_s3_knots_match_knot_floer_genus(name):
    # For a knot in S^3, x(Seifert class) = 2g - 1, and HFK detects g.
    g = snappy.Manifold(name).exterior_to_link().knot_floer_homology()["seifert_genus"]
    B, vs = norm_and_surfaces(name)
    assert all(-chi == 2 * g - 1 for *_, chi in vs)


@pytest.mark.parametrize("name,genus,chi", [
    ("m034", 3, -5),   # knot in L(4,1); fibred, genus 3
    ("m115", 5, -9),   # = H01, knot in L(5,2)
    ("m175", 4, -7),   # knot in L(5,1); fibred, genus 4
])
def test_cusped_census_knots_in_lens_spaces(name, genus, chi):
    B, vs = norm_and_surfaces(name)
    assert all((g, b, c) == (genus, 1, chi) for _, g, b, c in vs)


@pytest.mark.parametrize("fname,chi", [
    ("K1_T31R.tri", -9),   # core of L(5,2) # right-handed trefoil (graph manifold)
    ("K2_F41.tri", -9),    # other core # figure-eight (toroidal)
    ("H01.tri", -9),       # hyperbolic, same class
    ("H17.tri", -9),
])
def test_knots_in_L52(fname, chi):
    M = snappy.Manifold(os.path.join(DATA, fname))   # U already filled at (5,2)
    B, vs = norm_and_surfaces(M)
    assert all(c == chi for *_, c in vs)


def test_solid_torus_exterior_raises():
    # The core of a Heegaard solid torus has norm 0; tnorm cannot draw that ball.
    M = snappy.Manifold(os.path.join(DATA, "K1.tri"))
    with pytest.raises(ComputationError):
        tnorm.load(M, quiet=True).norm_ball
