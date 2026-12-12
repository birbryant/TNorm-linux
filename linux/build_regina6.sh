#!/usr/bin/env bash
# Build a Linux wheel of regina6 6.1.0b1 (Regina 6.0.1 for Python), which tnorm needs.
# PyPI only has macOS arm64 wheels, and the sdist does not build on current Linux.
#
# Usage (inside the virtual environment you will use for tnorm):
#     bash linux/build_regina6.sh                 # build, then install the wheel
#     REGINA6_JOBS=8 bash linux/build_regina6.sh  # number of parallel compiles (default: all cores)
#     REGINA6_INSTALL=0 bash linux/build_regina6.sh   # only build the wheel into dist/
#
# Where the source tarball comes from (first one found; the SHA-256 is always checked):
#     1. $REGINA6_SDIST, a path to regina6-6.1.0b1.tar.gz
#     2. $REGINA6_URL
#     3. PyPI
#
# Needs a C++17 compiler, and headers for Python, GMP, bzip2, zlib and Boost.
#     Debian/Ubuntu: sudo apt install build-essential python3-dev libgmp-dev libbz2-dev zlib1g-dev libboost-dev
#     Fedora/RHEL:   sudo dnf install gcc-c++ python3-devel gmp-devel bzip2-devel zlib-devel boost-devel
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VERSION=6.1.0b1
SHA256=4a6f17b4a11e4a7de30aa222906d658bf922de422740a892126d61200dfd7909
REPO="${TNORM_REPO:-OWNER/TNorm}"          # set when the repository is published
REGINA6_URL="${REGINA6_URL:-https://github.com/$REPO/releases/download/regina6-$VERSION/regina6-$VERSION.tar.gz}"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
TARBALL="$WORK/regina6-$VERSION.tar.gz"

if [ -n "${REGINA6_SDIST:-}" ]; then
    cp "$REGINA6_SDIST" "$TARBALL"
elif [ -f "$HERE/vendor/regina6-$VERSION.tar.gz" ]; then
    cp "$HERE/vendor/regina6-$VERSION.tar.gz" "$TARBALL"
elif [[ "$REGINA6_URL" != *OWNER/* ]] && curl -fsSL -o "$TARBALL" "$REGINA6_URL"; then
    echo "Downloaded $REGINA6_URL"
else
    python -m pip download --no-deps --no-binary :all: "regina6==$VERSION" -d "$WORK/dl"
    mv "$WORK/dl/regina6-$VERSION.tar.gz" "$TARBALL"
fi
echo "$SHA256  $TARBALL" | sha256sum -c -

mkdir "$WORK/src"
tar xzf "$TARBALL" -C "$WORK/src" --warning=no-unknown-keyword
cd "$WORK/src/regina6-$VERSION"
patch -p1 < "$HERE/regina6-$VERSION-linux.patch"

DIST="${REGINA6_DIST:-$HERE/../dist}"
mkdir -p "$DIST"
python -m pip wheel --no-deps -w "$DIST" .
if [ "${REGINA6_INSTALL:-1}" != 0 ]; then
    python -m pip install --force-reinstall --no-deps "$DIST"/regina6-$VERSION-*.whl
    python -c "import regina; print('regina', regina.versionString(), 'OK')"
fi
