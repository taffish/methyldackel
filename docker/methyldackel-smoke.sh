#!/bin/sh
set -eu

mode="${1:-}"
fixture=/opt/methyldackel/share/testdata
tmp=

cleanup() {
    if [ -n "$tmp" ]; then
        rm -rf "$tmp"
    fi
}

prepare_fixture() {
    tmp="$(mktemp -d "/tmp/taf-methyldackel-${mode}.XXXXXX")"
    trap cleanup EXIT HUP INT TERM
    cp "$fixture/cg100.fa" "$fixture/cg100.fa.fai" "$fixture/cg_aln.bam" "$fixture/cg_aln.bam.bai" "$tmp/"
}

case "$mode" in
    identity)
        command -v MethylDackel >/dev/null
        MethylDackel --version | grep -F "0.6.1 (using HTSlib version " >/dev/null
        MethylDackel --help 2>&1 | grep -F "Commands:" >/dev/null
        MethylDackel extract --help 2>&1 | grep -F "Usage: MethylDackel extract" >/dev/null
        MethylDackel mbias --help 2>&1 | grep -F "Usage: MethylDackel mbias" >/dev/null
        MethylDackel mergeContext --help 2>&1 | grep -F "Usage: MethylDackel mergeContext" >/dev/null
        MethylDackel perRead --help 2>&1 | grep -F "Usage: MethylDackel perRead" >/dev/null
        ;;
    extract)
        prepare_fixture
        MethylDackel extract -q 2 -o "$tmp/extract" "$tmp/cg100.fa" "$tmp/cg_aln.bam"
        test -s "$tmp/extract_CpG.bedGraph"
        test "$(wc -l < "$tmp/extract_CpG.bedGraph")" -gt 1
        grep -F 'track type="bedGraph"' "$tmp/extract_CpG.bedGraph" >/dev/null
        ;;
    mbias)
        prepare_fixture
        MethylDackel mbias --noSVG -q 2 "$tmp/cg100.fa" "$tmp/cg_aln.bam" > "$tmp/mbias.tsv"
        test -s "$tmp/mbias.tsv"
        grep -F "Strand" "$tmp/mbias.tsv" >/dev/null
        grep -F "nMethylated" "$tmp/mbias.tsv" >/dev/null
        ;;
    merge-context)
        prepare_fixture
        MethylDackel extract -q 2 -o "$tmp/single" "$tmp/cg100.fa" "$tmp/cg_aln.bam"
        MethylDackel mergeContext -o "$tmp/merged.bedGraph" "$tmp/cg100.fa" "$tmp/single_CpG.bedGraph"
        test -s "$tmp/merged.bedGraph"
        test "$(wc -l < "$tmp/merged.bedGraph")" -gt 1
        grep -F "merged Methylation metrics" "$tmp/merged.bedGraph" >/dev/null
        ;;
    per-read)
        prepare_fixture
        MethylDackel perRead -q 2 -o "$tmp/per-read.tsv" "$tmp/cg100.fa" "$tmp/cg_aln.bam"
        test -s "$tmp/per-read.tsv"
        test "$(wc -l < "$tmp/per-read.tsv")" -gt 0
        ;;
    *)
        echo "Usage: methyldackel-smoke.sh {identity|extract|mbias|merge-context|per-read}" >&2
        exit 2
        ;;
esac
