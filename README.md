# TNorm-linux (Regina 7 port)

TNorm computes the Thurston norm unit ball of finite volume orientable
hyperbolic 3-manifolds.

**TNorm was written by William Worden** ([wtworden/TNorm](https://github.com/wtworden/TNorm)),
building on the theory of transversely oriented spun normal surfaces of
Cooper, Tillmann and Worden. This repository, [birbryant/TNorm-linux](https://github.com/birbryant/TNorm-linux), is a port of his code to
Regina 7. All of the norm ball computation (the H2 maps, Euler characteristics,
the norm ball and its dual, and the GUI) is his. The port only replaces the
parts that Regina 7 removed and fixes problems with current Python, Pillow and
Linux. Please cite his work when using TNorm. His original README is
reproduced in full at the bottom of this file.

William Worden's original installs only on macOS, because it depends on Regina 6, whose pip packages 
are macOS-only and which does not build on current Linux. This port runs on Linux by moving to Regina 7, 
which installs from pip on Linux and macOS.

**Maintainer of this port:** Birch Bryant ([birbryant](https://github.com/birbryant)),
at [birbryant/TNorm-linux](https://github.com/birbryant/TNorm-linux). Please
report problems with the Regina 7 version there, not to William Worden.

Licensed under the GNU GPL v3, as is the original (see `LICENSE`).

This branch (`tnorm-regina-7`) runs William Worden's tnorm on **Regina 7.4** (pip
wheels on Linux, macOS), with no regina6 build.

## What changed

Regina 7 removed transversely oriented quad coordinates (`NS_ORIENTED_QUAD`,
`orientedQuads()`), on which tnorm is built. They are rebuilt in
`tnorm/qtons/`:

* `equations.py`: the oriented quad matching equations, two per internal
  edge, written to match Regina 6.0.1's `nsvectororientedquad.cpp`
  line for line (same coordinate order, orientation convention and row
  order), plus Regina 6's admissibility constraints.
* `enumerate.py`: admissible vertex (or fundamental) qtons, with a choice of
  backend:
  * `regina`: Regina 7's C++ double description with the admissibility
    constraints applied during enumeration (the algorithm Regina 6 ran).
  * `hybrid`: an LP-pruned tree split on the quad type of the first few
    tetrahedra (Burton–Ozlen style), then the double description on each
    branch, in parallel. Each branch is a coordinate face of the cone, so
    the union is exactly the same set.
  * `auto` (default): `regina` below 10 tetrahedra, `hybrid` from 10 up.
* `surfaces.py`: stand-ins for Regina 6's oriented-quad `NormalSurface`
  objects (`orientedQuads`, `quads`, `name`...), delegating `isCompact`,
  `cutAlong`, `eulerChar`, ... to a Regina 7 quad-coordinate surface.

Other changes:

* `TN_wrapper.load(..., backend='auto', qtons_kind='vertex', verify_closed=True)`.
  `verify_closed=False` skips tnorm's closed-surface step for one-cusped,
  b1 = 1 manifolds (see below).
* **Bug found when using Regina 7**: `SnapPeaTriangulation(snappea_string)` sometimes
  relabels the tetrahedra (nondeterministically), so SnapPy's peripheral
  curves no longer match. tnorm now builds `SnapPeaTriangulation(Triangulation3(s))`,
  which keeps SnapPy's labelling, and asserts that it does.
* Regina 7 renames: `homologyH1()` -> `homology()`, `NS_QUAD` -> `NormalCoords.Quad`,
  `NormalSurfaces.enumerate(...)` -> `NormalSurfaces(...)`.
* Merged the lens-space patch from the tnorm-linux fork (peripheral homology
  whenever there is one cusp and b1 = 1; error instead of a wrong ball when the
  norm is 0).
* `tnorm/extras/knot_norm.py`: `generator_norm(W)` gives -chi/|k| over qtons,
  normalised to the integral generator of H2(M, dM).

## Install

### SageMath

SageMath is now installed via conda-forge. If you do not currently have Sage, follow the official guide

https://doc.sagemath.org/html/en/installation/conda.html

In short: install Miniforge, then

    conda create -n sage sage        # or: mamba create -n sage sage
    conda activate sage
    sage --version                   # check it works

The environment name "sage" is what the commands below assume.

### Sage from conda (works with Python 3.14)
    conda activate sage                      # your conda env with Sage
    "$CONDA_PREFIX/bin/python" -m venv --system-site-packages venv
    source venv/bin/activate
    pip list --format=freeze > conda-pins.txt
    pip install -c conda-pins.txt regina==7.4.1 snappy scipy
    pip install -c conda-pins.txt -e ./

Every new terminal: `conda activate sage`, then `source venv/bin/activate`.
Conda must stay active underneath: Sage's compiled libraries are found
through it. --system-site-packages lets the venv see conda's Sage; the
-c pins stop pip from upgrading anything conda installed.

## Usage

With the environment active (see Install):

    python -c "import tnorm; W = tnorm.load('m130'); print(W.norm_ball.vertices())"

or inside Sage:

    sage: import tnorm
    sage: W = tnorm.load('m130')
    sage: W.norm_ball.vertices()

The vertices are at (-1) and (1), as in the original README. Surface indices
can differ from Regina 6's, because the port lists qtons in sorted order.

To start the graphical app:

    python -m tnorm.app

---

## Original README (William Worden)

The text below is the README of the original
[wtworden/TNorm](https://github.com/wtworden/TNorm), unchanged. Its install
instructions are for Regina 6 and macOS Sage and are kept for reference; use
the Install section above for this version.

### TNorm

TNorm is a package for computing the Thurston norm unit ball of finite volume orientable hyperbolic 3-manifolds. Currently, tnorm must be installed in Sage. 

There are two ways to get Tnorm up and running. Below is the easy way, scroll down for the hard way (not recommended).

Installing Tnorm:

MacOS:

Install the latest stable version of Sage_macOS, which is a version of Sage packaged by Marc Culler that makes everything work on a Mac without any headaches (thank you, Marc!):

https://github.com/3-manifolds/Sage_macOS/releases/latest  (scroll to bottom and click on SageMath-9.X.dmg)

After opening the installer, drag SageMath-9-X into the Applications folder, then be sure to install Recommended.pkg by double clicking on it and following the prompts.

Next, open a terminal and open sage:

	$: sage

then install tnorm:

	sage: %pip install tnorm

In the course of installing tnorm, Regina and SnapPy will be installed automatically.


To run the tnorm graphical user interface app:

	$ sage -python -m tnorm.app

To get started:

	sage: W=tnorm.load('m130')
	sage: B=W.norm_ball
	sage: B.vertices()
	[Vertex 0: represented by (1/2)* S_1,2 at (-1), mapped from surface with index 10,
	Vertex 1: represented by (1/2)* S_1,2 at (1), mapped from surface with index 0]
	sage: 

Support for hyperbolic 3-manifolds that are not multi-component links in rational homology 3-spheres has been added very recently, and has not been thoroughly tested yet. If you get any results that don't make sense, please email me at wworden@holyfamily.edu.

TO DO:

* add feature: determine fiberedness of a hyp 3-mfld (this is a long-term goal)
* remove Sage dependence (this has become low-priority, since installing in Sage is now easy).
* better documentation throughout.



The HARD(ish) way (not recommended, but left here to remind us how difficult things were in the old days!):


1. Install latest Sage:
	
	1a. Download from http://mirrors.mit.edu/sage/osx/intel/index.html. Choose the most recent version, ending in x86_64.dmg.
	
	1b. double click on the downloaded file, then after it unpacks, copy the SageMath folder to your Applications folder

2. Unquarantine sage:
	
	2a. open Terminal (in Applications/Utilities)
	
	2b. In terminal, type (without $ sign):
		 
		 $ xattr -rd com.apple.quarantine /Applications/SageMath
		
	(note: for the above, "/Applications/" is the path to SageMath. This may be different if you put it (for example) in the applications folder at the user lever, i.e., /Users/USERNAME/Applications/SageMath)

	2c. Open System Preferences —> Security and Privacy —> Privacy, then scroll on the left side down to "Full Disk Access" and select it. On the right side (after clicking the lock and entering password, if needed), click “+” button, then navigate to Applications/SageMath/ and select sage.

3. Make a sage alias:
	
	3a. in Terminal, type 
	
		$ open -e .bash_profile
	
	3b. this will open a file in TextEdit. At the top, add the line 
	
		$ alias sage='/Applications/SageMath/sage'
	
	(change the path as needed if your SageMath is in a different location)

4. Fix Sage’s SSL (this is now easy thanks to Nathan Dunfield):

	4a. Download https://github.com/3-manifolds/fix_mac_sage/releases/download/v1.0_as_released/fix_mac_sage9.tar.gz , then double click on it to unpack it.
	
	4b. In Terminal, type: 
	
		$ cd ~/Downloads; sage -python -m fix_mac_sage9.fix

5. Install tnorm (snappy and sageRegina will be installed automatically, if they are not already installed):
	
	5a: In Terminal, type: 
	
		$ sage -python -m pip install tnorm
