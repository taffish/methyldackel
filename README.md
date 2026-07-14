# methyldackel

`methyldackel` packages [MethylDackel](https://github.com/dpryan79/MethylDackel)
for TAFFISH.

Package identity:

- name: `methyldackel`
- command: `taf-methyldackel`
- kind: `tool`
- version: `0.6.1-r1`
- TAFFISH app license: Apache-2.0
- upstream license: MIT

## What This App Packages

The image builds MethylDackel 0.6.1 from the official `0.6.1` source tag. It
applies a two-line portability fix so `mergeContext` and `perRead` correctly
handle `getopt_long()` termination on platforms where plain `char` is unsigned.
This changes only the C return-value type from `char` to `int`; command behavior,
algorithms, defaults, and output formats are unchanged. The image uses Debian's
HTSlib runtime and a statically linked libBigWig implementation while preserving
HTSlib/libcurl support for BAM, CRAM, and supported remote inputs. The TAFFISH
entrypoint is deliberately thin and does not alter upstream arguments or output.

## Scope

This app supports all four upstream subcommands:

- `extract`: per-cytosine or merged CpG/CHG/CHH methylation metrics, including
  bedGraph, methylKit, fraction, count, logit, cytosine-report, bigWig
  mappability, and BBM options.
- `mbias`: position-dependent methylation-bias metrics as SVG or tabular output.
- `mergeContext`: merge previously extracted single-cytosine metrics into
  per-CpG or per-CHG records.
- `perRead`: per-read CpG methylation summaries.

This app does not include a bisulfite aligner, read trimmer, reference genome,
or project-specific filtering policy. No external database is required.

## Container Contents

- `MethylDackel`: the complete upstream 0.6.1 command-line program.
- HTSlib and libcurl runtime libraries for BAM/CRAM and supported URL access.
- libBigWig linked into MethylDackel for mappability bigWig and BBM paths.
- Upstream README, changelog, BBM specification, license, source provenance,
  and minimal smoke fixtures under `/opt/methyldackel/share`.

`samtools` is not bundled. It is not an executable dependency of MethylDackel;
use a separate TAFFISH app when explicit `faidx` or alignment indexing is
needed.

## Usage

Because `extract`, `mbias`, `mergeContext`, and `perRead` are subcommands of
`MethylDackel`, use the explicit packaged command form:

```bash
taf-methyldackel MethylDackel extract reference.fa sample.sorted.bam -o sample
taf-methyldackel MethylDackel mbias reference.fa sample.sorted.bam sample
taf-methyldackel MethylDackel perRead -o sample.per-read.tsv reference.fa sample.sorted.bam
```

Merge a previously generated single-cytosine bedGraph:

```bash
taf-methyldackel MethylDackel mergeContext \
  -o sample.merged.CpG.bedGraph \
  reference.fa sample_CpG.bedGraph
```

Request CHG and CHH output and merge complementary cytosines during extraction:

```bash
taf-methyldackel MethylDackel extract \
  --CHG --CHH --mergeContext -@ 8 \
  -o sample reference.fa sample.sorted.bam
```

Use mappability filtering from bigWig or an existing BBM file:

```bash
taf-methyldackel MethylDackel extract \
  -M bismap_mappability.bw -o sample reference.fa sample.sorted.bam

taf-methyldackel MethylDackel extract \
  -B bismap_mappability.bbm -o sample reference.fa sample.sorted.bam
```

For wrapper and upstream help/version:

```bash
taf-methyldackel --help
taf-methyldackel -- --help
taf-methyldackel -- --version
taf-methyldackel MethylDackel extract --help
```

## Inputs and Indexes

`extract`, `mbias`, and `perRead` expect coordinate-sorted BAM or CRAM input.
The reference FASTA and alignment should be indexed. HTSlib can create a
missing `.fai` or BAM index when the containing directory is writable, but
prebuilding `reference.fa.fai` and `sample.sorted.bam.bai` is recommended for
read-only mounts and production runs. CRAM input must be compatible with the
provided reference.

Region strings and BED inclusion files are supported by the relevant upstream
subcommands. MethylDackel applies upstream defaults for MAPQ, base quality,
alignment flags, overlapping mates, duplicate handling, and conversion
efficiency; review `MethylDackel extract --help` before production analysis.

## Outputs

`extract` writes one or more files beside the requested `-o` prefix, normally
including `<prefix>_CpG.bedGraph` and optional CHG/CHH or alternate-format
files. `mbias` writes strand-specific SVG files unless `--noSVG` is selected;
`--txt` also emits tabular metrics to standard output. `mergeContext` and
`perRead` write to standard output unless `-o` is supplied.

Mount or run from a host directory where output should be retained. TAFFISH
forwards standard input, standard output, and standard error.

## Resources, Networking, and Platform

- Native image platforms: `linux/amd64` and `linux/arm64`.
- `-@ INT` controls upstream worker threads where supported.
- No database or reference bundle is embedded.
- HTSlib/libcurl can open supported remote resources, but network policy,
  credentials, reference caching, and remote-resource stability remain the
  user's responsibility. The package smoke tests are fully offline.

## Boundaries

- MethylDackel consumes BS-seq alignments; it does not verify that an input BAM
  was produced by a compatible bisulfite-aware aligner.
- The upstream `perRead` documentation warns that alignments spanning more than
  10 kb are not handled correctly in version 0.6.1.
- Methylation-bias trimming suggestions require visual and experimental review;
  the app does not choose biological cutoffs for the user.
- Smoke tests establish packaging integrity and representative execution, not
  scientific validity for a production dataset.

## Testing

The builder runs the complete upstream `tests/test.py` suite. Final-image and
index smoke checks independently cover runtime identity/help plus real
`extract`, tabular `mbias`, `mergeContext`, and `perRead` paths on the upstream
miniature BAM/FASTA fixture on both declared architectures. Dynamic-library
resolution is also checked. The portability patch is retained in the app source
and recorded in `/opt/methyldackel/share/doc/methyldackel/source.txt`.

## License and Citation

The TAFFISH packaging files are Apache-2.0 licensed. MethylDackel remains under
its upstream MIT license, copied into the image. Upstream states that there is
no dedicated MethylDackel publication and asks users to cite the versioned
[MethylDackel repository](https://github.com/dpryan79/MethylDackel).
