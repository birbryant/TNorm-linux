import os
import setuptools

this_directory = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(this_directory, 'tnorm', 'version.py')).read())  # defines __version__

with open(os.path.join(this_directory, "README.md")) as fh:
    long_description = fh.read()

# Sage is required at run time but is not a pip dependency: use conda's sage,
# a system Sage, or `pip install passagemath-standard`.
setuptools.setup(
    name='tnorm',
    version=__version__ + '+regina7',
    author="William Worden",
    author_email="wtworden@gmail.com",
    maintainer="Birch Bryant",
    maintainer_email="bbryant3@una.edu",
    description="Thurston norm unit ball: Regina 7 / Linux port of William Worden's tnorm (originally macOS only)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/birbryant/TNorm-linux",
    packages=setuptools.find_packages(),
    include_package_data=True,
    install_requires=['regina>=7.4', 'snappy>=3.0', 'networkx>=2.4', 'scipy'],
    python_requires='>=3.9',
)
