# tnorm (Thurston norm ball calculator) with deprecated Regina 6, SnapPy and Sage (via passagemath).
#   docker build -t tnorm .
#   docker run -it --rm -v "$PWD":/work tnorm          # IPython with tnorm; your files are in /work
#   docker run --rm tnorm python -m pytest -q /opt/TNorm/tests_linux

FROM ubuntu:24.04 AS build
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential ca-certificates curl patch python3-dev python3-venv \
        libgmp-dev libbz2-dev zlib1g-dev libboost-dev \
    && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH
WORKDIR /src/TNorm
COPY . .
RUN pip install --no-cache-dir --upgrade pip setuptools wheel \
    && REGINA6_INSTALL=0 REGINA6_DIST=/wheels bash linux/build_regina6.sh \
    && pip wheel --no-deps -w /wheels .

FROM ubuntu:24.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates python3 python3-venv libgmp10 libgmpxx4ldbl libbz2-1.0 zlib1g \
    && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH
COPY linux/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements.txt ipython
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir --no-deps /wheels/*.whl
COPY tests_linux /opt/TNorm/tests_linux
RUN python -c "import tnorm, regina; print('tnorm OK, regina', regina.versionString())"
WORKDIR /work
CMD ["ipython", "-i", "-c", "import tnorm, snappy, regina"]
