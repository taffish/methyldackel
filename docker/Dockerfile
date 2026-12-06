FROM debian:12-slim AS builder

ARG DEBIAN_FRONTEND=noninteractive
ARG METHYLDACKEL_VERSION=0.6.2
ARG METHYLDACKEL_SHA256=ee8d7c114599ce35b41b999bf82527a21bc85eb23281d5d39bff28f81c258882

# Debian tags and apt repositories may change. Keep source/patch identities fixed;
# use the verified retained OCI for exact old bytes. A dependency refresh needs
# a new build and native runtime gates, not a weaker checksum or smoke assertion.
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

# A missing or changed tag archive must be investigated against the fixed commit.
# Restore verified bytes from the evidence archive; do not merely replace its hash.
RUN set -eux; \
    curl --fail --location --retry 3 --connect-timeout 20 --max-time 180 -o methyldackel.tar.gz "https://github.com/dpryan79/MethylDackel/archive/refs/tags/${METHYLDACKEL_VERSION}.tar.gz"; \
    echo "${METHYLDACKEL_SHA256}  methyldackel.tar.gz" | sha256sum -c -; \
    mkdir src; \
    tar -xzf methyldackel.tar.gz -C src --strip-components=1

WORKDIR /tmp/methyldackel-build/src

COPY docker/methyldackel-perread-init.patch /tmp/methyldackel-perread-init.patch
COPY docker/methyldackel-bbm-name.patch /tmp/methyldackel-bbm-name.patch
COPY docker/make-test-bigwig.c /tmp/make-test-bigwig.c

RUN set -eux; \
    patch --fuzz=0 -p1 < /tmp/methyldackel-perread-init.patch; \
    patch --fuzz=0 -p1 < /tmp/methyldackel-bbm-name.patch; \
    multiarch="$(gcc -print-multiarch)"; \
    make -j"$(nproc)" \
        CFLAGS="-O3 -Wall -pthread" \
        LIBBIGWIG="/usr/lib/${multiarch}/libBigWig.a"; \
    ./MethylDackel perRead -q 2 tests/cg100.fa tests/cg_aln.bam > /tmp/perread.tsv; \
    test "$(wc -l < /tmp/perread.tsv)" -eq 4; \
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
    cc /tmp/make-test-bigwig.c "/usr/lib/${multiarch}/libBigWig.a" -lcurl -lz -lm -o /tmp/make-test-bigwig; \
    /tmp/make-test-bigwig /opt/methyldackel/share/testdata/synthetic.bw; \
    install -Dm0644 /tmp/methyldackel-perread-init.patch /opt/methyldackel/share/doc/methyldackel/methyldackel-perread-init.patch; \
    install -Dm0644 /tmp/methyldackel-bbm-name.patch /opt/methyldackel/share/doc/methyldackel/methyldackel-bbm-name.patch; \
    install -Dm0644 /usr/share/doc/libbigwig-dev/copyright /opt/methyldackel/share/licenses/libbigwig/copyright; \
    mkdir -p /opt/methyldackel/share/upstream-tests; \
    cp -a tests/. /opt/methyldackel/share/upstream-tests/; \
    htslib_deb="$(dpkg-query -W -f='${Version}' libhts-dev)"; \
    libbigwig_deb="$(dpkg-query -W -f='${Version}' libbigwig-dev)"; \
    { \
        echo "MethylDackel ${METHYLDACKEL_VERSION}"; \
        echo "source=https://github.com/dpryan79/MethylDackel/archive/refs/tags/${METHYLDACKEL_VERSION}.tar.gz"; \
        echo "source_sha256=${METHYLDACKEL_SHA256}"; \
        echo "upstream_commit=1f4a193da23fd847d5764387c95b967f85d8cd97"; \
        echo "upstream_license=MIT"; \
        echo "htslib_debian=${htslib_deb}"; \
        echo "libbigwig_debian=${libbigwig_deb}"; \
        echo "patch=methyldackel-perread-init.patch; initialize perRead insert-size defaults to 0/2000 as in upstream extract/mbias"; \
        echo "patch=methyldackel-bbm-name.patch; allocate -N filename buffer; retain appended .bbm extension"; \
        echo "build=source; libBigWig linked statically; HTSlib and libcurl linked dynamically"; \
    } > /opt/methyldackel/share/doc/methyldackel/source.txt

FROM debian:12-slim

LABEL org.opencontainers.image.title="methyldackel" \
      org.opencontainers.image.description="TAFFISH wrapper for MethylDackel bisulfite-sequencing methylation extraction" \
      org.opencontainers.image.source="https://github.com/dpryan79/MethylDackel" \
      org.opencontainers.image.licenses="Apache-2.0"

ARG DEBIAN_FRONTEND=noninteractive
ARG METHYLDACKEL_VERSION=0.6.2
ARG METHYLDACKEL_SHA256=ee8d7c114599ce35b41b999bf82527a21bc85eb23281d5d39bff28f81c258882
ENV TAFFISH_ENV=TAFFISH \
    TAFFISH_NAME=methyldackel \
    TAFFISH_VERSION=${METHYLDACKEL_VERSION} \
    TAFFISH_RELEASE=1

# Runtime apt packages share the drift boundary above; recorded installed versions
# and retained images are evidence, not an input dependency lock.
RUN set -eux; \
    apt-get -o Acquire::Retries=5 update; \
    apt-get -o Acquire::Retries=5 install -y --no-install-recommends \
        ca-certificates \
        curl \
        grep \
        libhts3 \
        python3 \
        sed; \
    rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/methyldackel /opt/methyldackel
COPY docker/methyldackel-smoke.sh /opt/methyldackel/share/testdata/methyldackel-smoke.sh
COPY src/resource_validation.py /opt/methyldackel/lib/resource_validation.py
COPY docker/methyldackel-resources.py /opt/methyldackel/bin/methyldackel-resources
COPY docker/resource-smoke.py /opt/methyldackel/share/testdata/resource-smoke.py

RUN set -eux; \
    chmod 0755 /opt/methyldackel/share/testdata/methyldackel-smoke.sh; \
    ln -s /opt/methyldackel/bin/MethylDackel /usr/local/bin/MethylDackel; \
    chmod 0755 /opt/methyldackel/bin/methyldackel-resources; \
    ln -s /opt/methyldackel/bin/methyldackel-resources /usr/local/bin/methyldackel-resources; \
    chmod -R a+rX /opt/methyldackel; \
    grep -Fx "MethylDackel ${METHYLDACKEL_VERSION}" /opt/methyldackel/share/doc/methyldackel/source.txt >/dev/null; \
    grep -F "source_sha256=${METHYLDACKEL_SHA256}" /opt/methyldackel/share/doc/methyldackel/source.txt >/dev/null; \
    /opt/methyldackel/share/testdata/methyldackel-smoke.sh identity; \
    methyldackel-resources --help > /dev/null; \
    ldd "$(command -v MethylDackel)" > /tmp/methyldackel-ldd.txt; \
    if grep -F "not found" /tmp/methyldackel-ldd.txt; then exit 1; fi; \
    rm -f /tmp/methyldackel-ldd.txt

WORKDIR /work
