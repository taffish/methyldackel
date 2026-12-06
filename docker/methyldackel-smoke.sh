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

check_output() {
    stage="$1"; shift
    if output="$("$@" 2>&1)"; then
        printf '%s\n' "$output"
    else
        status=$?
        printf >&2 'methyldackel-smoke: %s failed (exit %s)\n%s\n' "$stage" "$status" "$output"
        return "$status"
    fi
}

check_help() {
    marker="$1"; shift
    text="$(check_output help "$@")"
    printf '%s\n' "$text" | grep -F "$marker" >/dev/null
}

case "$mode" in
    identity)
        command -v MethylDackel >/dev/null
        version="$(check_output version MethylDackel --version)"
        python3 -c 'import re,sys; s=sys.argv[1]; sys.exit(0 if re.fullmatch(r"0\.6\.2 \(using HTSlib version [0-9][0-9A-Za-z.+_-]*\)",s) else "methyldackel-smoke: version mismatch: "+repr(s))' "$version"
        check_help 'Commands:' MethylDackel --help
        check_help 'Usage: MethylDackel extract' MethylDackel extract --help
        check_help 'Usage: MethylDackel mbias' MethylDackel mbias --help
        check_help 'Usage: MethylDackel mergeContext' MethylDackel mergeContext --help
        check_help 'Usage: MethylDackel perRead' MethylDackel perRead --help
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
        MethylDackel mbias -q 2 "$tmp/cg100.fa" "$tmp/cg_aln.bam" "$tmp/plot"
        python3 -c 'import sys,xml.etree.ElementTree as E; r=E.parse(sys.argv[1]).getroot(); assert r.tag=="{http://www.w3.org/2000/svg}svg"; assert r.attrib["width"]==r.attrib["height"]=="660"; assert len(list(r))>20' "$tmp/plot_OT.svg"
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
        python3 -c 'import collections,sys; rows=open(sys.argv[1]).read().splitlines(); assert collections.Counter(rows)==collections.Counter(["read1\tchrCG\t0\t97.959184\t49","read1\tchrCG\t0\t100.000000\t49"]*2)' "$tmp/per-read.tsv"
        MethylDackel perRead -q 10 -o "$tmp/empty.tsv" "$tmp/cg100.fa" "$tmp/cg_aln.bam"
        test ! -s "$tmp/empty.tsv"
        ;;
    resources)
        python3 "$fixture/resource-smoke.py"
        ;;
    mappability)
        prepare_fixture
        MethylDackel extract -q 2 -M "$fixture/synthetic.bw" -N "$tmp/synthetic" -o "$tmp/bw" "$tmp/cg100.fa" "$tmp/cg_aln.bam"
        MethylDackel extract -q 2 -B "$tmp/synthetic.bbm" -o "$tmp/bbm" "$tmp/cg100.fa" "$tmp/cg_aln.bam"
        python3 -c 'import sys; a,b=[open(p).read().splitlines()[1:] for p in sys.argv[1:]]; assert a and a==b; assert all(len(row.split("\t"))==6 for row in a)' "$tmp/bw_CpG.bedGraph" "$tmp/bbm_CpG.bedGraph"
        ;;
    *)
        echo "Usage: methyldackel-smoke.sh {identity|extract|mbias|merge-context|per-read|resources|mappability}" >&2
        exit 2
        ;;
esac
