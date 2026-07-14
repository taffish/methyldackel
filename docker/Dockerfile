FROM debian:12-slim AS builder

ARG DEBIAN_FRONTEND=noninteractive
ARG METHYLDACKEL_VERSION=0.6.1
ARG METHYLDACKEL_SHA256=eeb1da4c830bcd9f3e6663a764947d957c41337643069524a4b545812fcf4819

RUN set -eux; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
        build-essential \
        ca-certificates \
        curl \
        libbigwig-dev \
        libhts-dev \
        python3; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /tmp/methyldackel-build

RUN set -eux; \
    curl -fsSL -o methyldackel.tar.gz "https://github.com/dpryan79/MethylDackel/archive/refs/tags/${METHYLDACKEL_VERSION}.tar.gz"; \
    echo "${METHYLDACKEL_SHA256}  methyldackel.tar.gz" | sha256sum -c -; \
    mkdir src; \
    tar -xzf methyldackel.tar.gz -C src --strip-components=1

WORKDIR /tmp/methyldackel-build/src

COPY docker/methyldackel-arm64-getopt.patch /tmp/methyldackel-arm64-getopt.patch

RUN set -eux; \
    patch -p1 < /tmp/methyldackel-arm64-getopt.patch; \
    multiarch="$(gcc -print-multiarch)"; \
    make -j"$(nproc)" \
        CFLAGS="-O3 -Wall -pthread" \
        LIBBIGWIG="/usr/lib/${multiarch}/libBigWig.a"; \
    python3 tests/test.py; \
    test -s tests/cg100.fa.fai; \
    strip MethylDackel; \
    install -Dm0755 MethylDackel /opt/methyldackel/bin/MethylDackel; \
    install -Dm0644 LICENSE /opt/methyldackel/share/licenses/methyldackel/LICENSE; \
    install -Dm0644 README.md /opt/methyldackel/share/doc/methyldackel/README.md; \
    install -Dm0644 CHANGELOG.md /opt/methyldackel/share/doc/methyldackel/CHANGELOG.md; \
    install -Dm0644 BBM_Specification.md /opt/methyldackel/share/doc/methyldackel/BBM_Specification.md; \
    install -Dm0644 tests/cg100.fa /opt/methyldackel/share/testdata/cg100.fa; \
    install -Dm0644 tests/cg100.fa.fai /opt/methyldackel/share/testdata/cg100.fa.fai; \
    install -Dm0644 tests/cg_aln.bam /opt/methyldackel/share/testdata/cg_aln.bam; \
    install -Dm0644 tests/cg_aln.bam.bai /opt/methyldackel/share/testdata/cg_aln.bam.bai; \
    htslib_deb="$(dpkg-query -W -f='${Version}' libhts-dev)"; \
    libbigwig_deb="$(dpkg-query -W -f='${Version}' libbigwig-dev)"; \
    { \
        echo "MethylDackel ${METHYLDACKEL_VERSION}"; \
        echo "source=https://github.com/dpryan79/MethylDackel/archive/refs/tags/${METHYLDACKEL_VERSION}.tar.gz"; \
        echo "source_sha256=${METHYLDACKEL_SHA256}"; \
        echo "upstream_commit=b6db120e96ec8cf9ab44e1b1074d2aa7af876932"; \
        echo "upstream_license=MIT"; \
        echo "htslib_debian=${htslib_deb}"; \
        echo "libbigwig_debian=${libbigwig_deb}"; \
        echo "patch=methyldackel-arm64-getopt.patch; char-to-int getopt return portability fix"; \
        echo "build=source; libBigWig linked statically; HTSlib and libcurl linked dynamically"; \
    } > /opt/methyldackel/share/doc/methyldackel/source.txt

FROM debian:12-slim

LABEL org.opencontainers.image.title="methyldackel" \
      org.opencontainers.image.description="TAFFISH wrapper for MethylDackel bisulfite-sequencing methylation extraction" \
      org.opencontainers.image.source="https://github.com/dpryan79/MethylDackel" \
      org.opencontainers.image.licenses="Apache-2.0"

ARG DEBIAN_FRONTEND=noninteractive
ARG METHYLDACKEL_VERSION=0.6.1
ARG METHYLDACKEL_SHA256=eeb1da4c830bcd9f3e6663a764947d957c41337643069524a4b545812fcf4819
ENV TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=methyldackel \
    TAFFISH_VERSION=${METHYLDACKEL_VERSION} \
    TAFFISH_RELEASE=1

RUN set -eux; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
        ca-certificates \
        grep \
        libhts3 \
        sed; \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/methyldackel /opt/methyldackel
COPY docker/methyldackel-smoke.sh /opt/methyldackel/share/testdata/methyldackel-smoke.sh

RUN set -eux; \
    chmod 0755 /opt/methyldackel/share/testdata/methyldackel-smoke.sh; \
    ln -s /opt/methyldackel/bin/MethylDackel /usr/local/bin/MethylDackel; \
    chmod -R a+rX /opt/methyldackel; \
    grep -Fx "MethylDackel ${METHYLDACKEL_VERSION}" /opt/methyldackel/share/doc/methyldackel/source.txt >/dev/null; \
    grep -F "source_sha256=${METHYLDACKEL_SHA256}" /opt/methyldackel/share/doc/methyldackel/source.txt >/dev/null; \
    /opt/methyldackel/share/testdata/methyldackel-smoke.sh identity; \
    /opt/methyldackel/share/testdata/methyldackel-smoke.sh extract; \
    /opt/methyldackel/share/testdata/methyldackel-smoke.sh mbias; \
    /opt/methyldackel/share/testdata/methyldackel-smoke.sh merge-context; \
    /opt/methyldackel/share/testdata/methyldackel-smoke.sh per-read; \
    ldd "$(command -v MethylDackel)" > /tmp/methyldackel-ldd.txt; \
    if grep -F "not found" /tmp/methyldackel-ldd.txt; then exit 1; fi; \
    rm -f /tmp/methyldackel-ldd.txt

WORKDIR /work
