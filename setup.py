
from __future__ import print_function

import os
import platform

import setuptools


with open("README.md", "r") as fh:
    long_description = fh.read()

this_directory = os.path.dirname(__file__)
source_directory = os.path.join(this_directory, 'tnorm')
exec(open(os.path.join(source_directory, 'version.py')).read())  # Load in the variable __version__.

# tnorm-linux patch: the old version of this file imported Sage and parsed
# platform.mac_ver() at build time, which fails on Linux and in isolated pip
# builds. Sage itself must be importable at run time (a Sage install, or the
# passagemath-standard wheels); it is not listed here so pip does not try to
# build it. Regina must be a 6.x build (tnorm needs transversely oriented quad
# coordinates, which Regina 7 removed): see the README for building regina6.
dependencies = ['networkx>=2.4', 'snappy>=3.0', 'regina6>=6.1.0b1,<7.0']

setuptools.setup(
    name='tnorm',  
    version=__version__,
    author="William Worden",
    author_email="wtworden@gmail.com",
    description="",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/wtworden/TNorm",
    packages=['tnorm', 'tnorm.kernel', 'tnorm.GUI', 'tnorm.test', 'tnorm.utilities', 'tnorm.extras'],
    package_data={
        'tnorm.GUI': ['images/spinpoly/*','images/icon/*','data/*'],
        'tnorm.utilities': ['data/x3d_templates/*', 'data/x3dom/*'],
        },
    install_requires=dependencies,
    classifiers=[
         "Programming Language :: Python :: 3",
         "License :: OSI Approved :: GNU General Public License v3 (GPLv3)",
         "Operating System :: OS Independent",
    ],
 )


## sage -python setup.py sdist bdist_wheel --universal
## twine upload dist/*

## to install dev version, cd to TNorm directory, then:
## sage -pip install -e .