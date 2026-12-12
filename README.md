# TNorm (Linux fork)

TNorm computes the Thurston norm unit ball of finite-volume orientable hyperbolic
3-manifolds (and, with care, some others), from SnapPy or Regina triangulations.

This is a fork of [wtworden/TNorm](https://github.com/wtworden/TNorm) by William Worden.
It makes tnorm build and run on current Linux systems, fixes knot exteriors in rational
homology spheres (e.g. knots in lens spaces), and packages everything so it keeps working
as its dependencies age. Worden's original README is kept at the bottom of this file.

## Quick start

```bash
# Docker (nothing else to install)
docker run -it --rm -v "$PWD":/work ghcr.io/birbryant/tnorm-linux      # IPython with tnorm loaded
```

```python
import tnorm
W = tnorm.load('m130')
W.norm_ball.vertices()   # (1/2)*S_1,2 at (-1) and (1)
```

## Why a fork

The PyPI release of tnorm (1.0.6) depends on `regina6`, which has wheels only for
macOS on Apple silicon. On Linux, pip falls back to the regina6 source package,
and that fails to compile with current compilers. This fork adds a small patch and
a build script for regina6, and gets Sage from the `passagemath` wheels, so no
Sage distribution is needed.

Regina 7 can't be used. tnorm works in transversely oriented quad coordinates
(`NS_ORIENTED_QUAD`, `orientedQuads`), and Regina 7 removed them.

## Where this runs

Ubuntu 24.04, g++ 13.3, on 2026-12-12, with Python 3.12.3 (Ubuntu's own, in the Docker
image) and Python 3.13 (a virtual environment, including uv's CPython 3.13.14). All 14
tests pass on each. Python 3.14 is not supported yet, because Sage (passagemath 10.5) does
not support it. Building regina6 takes about 14 minutes on 4 cores. The Docker image is
about 5.7 GB, almost all of it Sage.

| package | version |
|---|---|
| passagemath-standard (Sage) | 10.5.49 |
| snappy | 3.3.2 |
| regina6 (built here) | 6.1.0b1 (Regina 6.0.1) |
| networkx | 3.7 |

## Three ways to install

1. **Docker / Apptainer (simplest, most durable).** Everything is frozen in one image.
   ```bash
   docker pull ghcr.io/birbryant/tnorm-linux          # or build it yourself: docker build -t tnorm .
   docker run -it --rm -v "$PWD":/work ghcr.io/birbryant/tnorm-linux   # your files are in /work
   apptainer build tnorm.sif docker://ghcr.io/birbryant/tnorm-linux    # for clusters
   ```
2. **Pre-built wheel.** The GitHub release `regina6-6.1.0b1` has regina6 wheels for
   Linux x86_64 (`cp312` = Python 3.12, `cp313` = Python 3.13). Do steps 1–3 below, then
   `pip install regina6-6.1.0b1-cp3XX-*.whl` instead of step 4.
3. **Build from source**, below.

The regina6 source tarball (90 MB, byte-identical to the one on PyPI) is attached to
the same release, so the build keeps working if PyPI drops it.
`linux/build_regina6.sh` looks for it on the release, then on PyPI,
and always checks its SHA-256.

## Build from source

```bash
# 1. System packages: compiler and headers (Debian/Ubuntu shown)
sudo apt install build-essential python3-dev python3-venv python3-tk libgmp-dev libbz2-dev zlib1g-dev libboost-dev
#    Fedora/RHEL: sudo dnf install gcc-c++ python3-devel python3-tkinter gmp-devel bzip2-devel zlib-devel boost-devel

# 2. A virtual environment with Python 3.12 or 3.13.
git clone https://github.com/birbryant/TNorm-linux.git
cd TNorm
python3 -m venv ~/tnorm-env
source ~/tnorm-env/bin/activate
pip install --upgrade pip
#    If your python3 is 3.14 or newer, make the venv with uv instead, which downloads
#    a self-contained Python 3.13:
#      curl -LsSf https://astral.sh/uv/install.sh | sh && source ~/.bashrc
#      uv venv --python 3.13 --seed ~/tnorm-env && source ~/tnorm-env/bin/activate

# 3. Sage (passagemath wheels), SnapPy, and the test dependencies
pip install -r linux/requirements.txt

# 4. Build and install regina6: fetches the sdist (see above), checks its SHA-256,
#    applies linux/regina6-6.1.0b1-linux.patch, and leaves the wheel in dist/.
bash linux/build_regina6.sh          
# REGINA6_JOBS=N sets the number of parallel compiles

# 5. tnorm itself
pip install --no-deps ./

```

After building it once, you can copy the wheel in `dist/` to any machine with the
same Python version and a compatible glibc, and `pip install` it there.

## Usage

Run tnorm from a plain Python (or IPython) session; `sage` itself is not needed.
`import sage.all` takes a few seconds the first time. The graphical app is
`python -m tnorm.app` (it needs tkinter: `python3-tk` on Ubuntu).

## What this fork changes in tnorm

1. **`setup.py`** no longer imports Sage or parses `platform.mac_ver()` at build
   time (both failed on Linux). It depends on `regina6>=6.1.0b1,<7`.
2. **Knots in rational homology spheres.** When the manifold has one cusp and
   b₁ = 1, tnorm now always uses the peripheral homology map. Before, a filled
   manifold (such as a knot exterior in a lens space) went down the simplicial
   homology route, which crashed with `ValueError: number of columns of self must
   equal number of columns of right-hand side`, because the spun surfaces need not
   span H₂. Pass `force_simplicial_homology=True` to get the old behaviour.
3. **Norm zero.** If the norm-minimizing surface is a disc or annulus (e.g. the
   exterior is a solid torus), tnorm now raises `ComputationError` instead of
   returning a ball with vertices at ±1.
4. The `Polyhedron` attached to a b₁ = 1 ball now has the same vertices as the ball.
5. **GUI:** `Image.ANTIALIAS` (removed in Pillow 10) is replaced by `Image.LANCZOS`,
   and the Load button no longer has negative padding, which shrank it on Linux.

See `CHANGELOG.md` for the full list and `git log` for the details.

## Things to know when reading results

* For b₁ = 1, tnorm checks its answer against the least genus of a closed
  non-separating vertex normal surface in the filling along the rational
  longitude, and uses that if they differ. Compare the Euler characteristic of
  the minimizing surface (`v.euler_char()`), not only the coordinates. The
  coordinate of a vertex depends on which homology map was used: m130 gives ±1
  with the peripheral map and ±1/2 with the simplicial map, for the same surface.
* tnorm is designed for hyperbolic manifolds. The non-hyperbolic examples in
  `tests_linux` (sums of a lens-space core with 3₁ and 4₁) give the expected
  values, but tnorm's own documentation warns that such results are not always
  correct.

## Licences and credit

tnorm was written by William Worden and is GPLv3 (see `LICENSE`; the old `setup.py`
classifier said MIT and has been corrected). This fork is also GPLv3. Regina
(Burton, Budney, Pettersson et al.) is GPLv2 or later; the release redistributes its
unmodified source tarball, and the Linux patch is in `linux/`. If you use tnorm in
research, please cite Worden's work and Regina.

---

# Original README (William Worden, macOS / Sage)

The text below is upstream's README, unchanged. Its install steps are for macOS
with a Sage distribution; on Linux, use the steps above.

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
		
	(note: for the above, "/Applications/" is the path to SageMath. This may be different if you put it (for example) in the applications folder at the user lever, i.e., /Users/your_username/Applications/SageMath)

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
