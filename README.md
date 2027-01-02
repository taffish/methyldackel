# MethylDackel

MethylDackel extracts methylation levels from bisulfite sequencing alignments and reports potential biases.

MethylDackel is developed by the [MethylDackel project](https://github.com/dpryan79/MethylDackel). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `methyldackel` · `0.6.2-r1`

📖 **Documentation** — Find installation instructions and package help on [TAFFISH Hub](https://taffish.github.io/en/apps/methyldackel/0.6.2-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/methyldackel) and [GHCR](https://github.com/taffish/methyldackel/pkgs/container/methyldackel).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

MethylDackel 0.6.2 provides `MethylDackel` for methylation extraction, bias plots and per-read summaries. The patched `perRead` subcommand accepts absolute BAM template lengths up to 2,000 and is unreliable for alignments spanning over 10 kb.

References are separate. Select `methyldackel-resources` to manage optional Bismap tracks. Downloads require explicit network and resource permissions.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install methyldackel 0.6.2-r1
```

## Quick Start

Use an indexed reference (`reference.fa`) and a matching coordinate-sorted, indexed BAM (`sample.sorted.bam`).

```sh
taf-methyldackel-v0.6.2-r1 MethylDackel extract reference.fa sample.sorted.bam -o sample
```

Look for CpG methylation estimates in `sample_CpG.bedGraph`.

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

Use mappability filtering from an explicitly chosen local bigWig or BBM file:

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

Run from the host output directory. For file names containing spaces, TAFFISH
0.12 command-mode arguments must retain their shell quotes through compilation:

```bash
taf-methyldackel MethylDackel extract -q 2 -o '"sample output"' \
  '"reference genome.fa"' '"sample sorted.bam"'
```

Ordinary outer quotes alone do not preserve grouping in the generated command.
Treat arguments as shell command text, not untrusted data. Prefer simple file
names when a name contains shell metacharacters. Docker and Podman run as the
invoking user so retained outputs are not root-owned.

### TAFFISH help

```sh
taf-methyldackel-v0.6.2-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/methyldackel/0.6.2-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Inputs and Outputs

### Inputs and Indexes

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

### Outputs

`extract` writes one or more files beside the requested `-o` prefix, normally
including `<prefix>_CpG.bedGraph` and optional CHG/CHH or alternate-format
files. `mbias` writes strand-specific SVG files unless `--noSVG` is selected;
`--txt` also emits tabular metrics to standard output. `mergeContext` and
`perRead` write to standard output unless `-o` is supplied.

The upstream M-bias SVG is a fixed-size static image (660×660); narrow windows
need horizontal scrolling or the viewer's zoom. Its native y-axis label says
`CpG Methylation %`, but the displayed scale is a fraction from 0 to 1
(1 means 100%). Curves, labels and trimming suggestions are retained unchanged;
consult the tabular metrics for exact values. There are no in-image filter or
download controls.

Mount or run from a host directory where output should be retained. TAFFISH
forwards standard input, standard output, and standard error.

## Technical Details

Release: [v0.6.2-r1](https://github.com/taffish/methyldackel/tree/v0.6.2-r1) · [Package manifest](https://github.com/taffish/methyldackel/blob/25ce855d0ec6cbd45267841876d8b452ac38f1b5/taffish.toml) · Image: `ghcr.io/taffish/methyldackel:0.6.2-r1`

<details>
<summary>Package overview</summary>

`methyldackel` packages [MethylDackel](https://github.com/dpryan79/MethylDackel)
for TAFFISH.

Package identity:

- name: `methyldackel`
- command: `taf-methyldackel`
- kind: `tool`
- version: `0.6.2-r1`
- TAFFISH app license: Apache-2.0
- upstream license: MIT

</details>

<details>
<summary>Installation notes and alternatives</summary>

Use `taf update` followed by
`taf install methyldackel 0.6.2-r1`. For a local source checkout,
maintainers can use `taf install --from .` from the app root. TAFFISH and a
working Docker, Podman or Apptainer backend are prerequisites; the libraries
needed inside the container are included in the image.

</details>

<details>
<summary>What This App Packages</summary>

The image builds MethylDackel 0.6.2 from the fixed official `0.6.2` source tag
(commit `1f4a193da23fd847d5764387c95b967f85d8cd97`). It includes two documented
minimal patches. First, initialize `perRead`'s insert-size limits to **0 and 2000**,
matching this release's `extract`/`mbias` defaults. Upstream added a filter but
left these fields uninitialized in `perRead`, causing ordinary reads to be lost.
The filter, methylation calculations, thresholds and output formats are not
rewritten. This is **not** identical to 0.6.1's unfiltered insert-size behavior:
`perRead` now accepts absolute BAM TLEN 0–2000 inclusive; 0.6.2 exposes no
`perRead` option to change those limits. Use this app only when that range is
appropriate. The previous ARM64 `getopt_long()` fix is already upstream and is
not applied again. Second, allocate an output-name buffer for `extract -N`
instead of appending into the original argument, which could corrupt the next
argument or cause an invalid free. The upstream behavior of appending `.bbm`
is retained: `-N output` writes `output.bbm`; `-N output.bbm` writes
`output.bbm.bbm`. BBM contents and mappability calculations are unchanged.
The image uses Debian's
HTSlib runtime and a statically linked libBigWig implementation while preserving
HTSlib/libcurl support for BAM, CRAM, and supported remote inputs. The TAFFISH
entrypoint is deliberately thin and does not alter upstream arguments or output.

</details>

<details>
<summary>Scope</summary>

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

</details>

<details>
<summary>Container Contents</summary>

- `MethylDackel`: the upstream 0.6.2 command-line program with the patches above.
- `methyldackel-resources`: explicit single-member Bismap installation/verification.
- HTSlib and libcurl runtime libraries for BAM/CRAM and supported URL access.
- libBigWig linked into MethylDackel for mappability bigWig and BBM paths.
- Upstream README, changelog, BBM specification, license, source provenance,
  and minimal smoke fixtures under `/opt/methyldackel/share`.

`samtools` is not bundled. It is not an executable dependency of MethylDackel;
use a separate TAFFISH app when explicit `faidx` or alignment indexing is
needed.

</details>

<details>
<summary>Resources, Networking, and Platform</summary>

- Native image platforms: `linux/amd64` and `linux/arm64`.
- Select the installed backend with `TAFFISH_CONTAINER_BACKEND=docker`,
  `podman`, or `apptainer`; the same wrapper commands below handle its binds.
- `-@ INT` controls upstream worker threads where supported.
- No database or reference bundle is embedded.
- HTSlib/libcurl can open supported remote resources, but network policy,
  credentials, reference caching, and remote-resource stability remain the
  user's responsibility. The package smoke tests are fully offline.

#### Optional Bismap resources

Normal extraction needs only your reference and alignment, not a downloaded
database. Bismap is optional and must match the reference assembly and read
length. The helper never chooses a scientific resource or adds `-M` for you.
Its fixed catalog contains only `hg38-k100-20170503`, the upstream-recommended
hg38, k=100 multi-read track (1,111,797,362 bytes, about 1.04 GiB). Other tracks
can be imported as separately named `local-*` members. No whole catalog is
downloaded automatically.

For a personal installation, prepare a physical parent directory without spaces:

```bash
md_root="${TAFFISH_USER_HOME:-$HOME/.local/share/taffish}/resources/methyldackel"
mkdir -p "$md_root"
export TAFFISH_METHYLDACKEL_RESOURCE_INSTALL_ROOT="$md_root"
taf-methyldackel methyldackel-resources list
taf-methyldackel methyldackel-resources install \
  --resource hg38-k100-20170503 --resource-root /resource-install --dry-run
# Only after reviewing the resource terms and the displayed space requirement:
taf-methyldackel methyldackel-resources install \
  --resource hg38-k100-20170503 --resource-root /resource-install \
  --allow-network --accept-resource-terms
unset TAFFISH_METHYLDACKEL_RESOURCE_INSTALL_ROOT
export TAFFISH_METHYLDACKEL_RESOURCE_ID=hg38-k100-20170503
taf-methyldackel methyldackel-resources verify /methyldackel-resource
taf-methyldackel MethylDackel extract \
  -M /methyldackel-resource/mappability.bw -o sample reference.fa sample.bam
```

Both network flags are required for download; do not use offline backend flags
on that preparation command. `--source local.bw` imports an already downloaded
file instead and still checks the fixed catalog identity. For your own track:

```bash
TAFFISH_METHYLDACKEL_RESOURCE_INSTALL_ROOT="$md_root" \
  taf-methyldackel methyldackel-resources install \
  --resource local-project-k100 --resource-root /resource-install \
  --source project.bw --sha256 REPLACE_WITH_FILE_SHA256 \
  --assembly my-assembly --kmer 100 --license-note '"User-authorized project data"'
```

The selected root contains exactly `resource.json` and `mappability.bw`.
Installation and automatic discovery use the same full schema, source identity,
size, SHA256 and bigWig envelope checks. Files cannot be symlinks or hardlinks.
A damaged or incompatible existing root fails without overwrite or fallback.
Install a new version under a new ID; the helper has no destructive `--force`.

For a site installation, the administrator creates an accessible physical parent
(for example `/srv/taffish/resources/methyldackel`) and runs the same preparation
command once as its owner, using `TAFFISH_METHYLDACKEL_RESOURCE_INSTALL_ROOT`.
Installed directories/files are 0755/0644. Keep the parent traversable by readers
and writable only by the administrator; ordinary users set
`TAFFISH_METHYLDACKEL_RESOURCE_PATH=/srv/taffish/resources/methyldackel/ID` and
reuse it read-only. Do not grant them write access to the download cache.
Sharing permission is separate from these technical permissions; see the license
boundary below.

Discovery priority is an explicit `TAFFISH_METHYLDACKEL_RESOURCE_PATH`, then the
selected `TAFFISH_METHYLDACKEL_RESOURCE_ID` under:
`$TAFFISH_USER_HOME/resources/methyldackel`,
`$TAFFISH_SYSTEM_HOME/resources/methyldackel`,
`/usr/local/share/taffish/resources/methyldackel`, `/opt/taffish/resources/methyldackel`.
Defaults for the first two are `~/.local/share/taffish` and `/usr/local/share/taffish`.
The first existing root must validate; a bad higher-priority root is not skipped.
No selector means no automatic resource mount. Set
`TAFFISH_METHYLDACKEL_RESOURCE_AUTO_MOUNT=0` to disable discovery.
Automatic mounting requires host Python 3 and a physical path containing only
letters, digits, `_ . / + -`; a missing selected root fails before analysis.
The writable install-root override takes priority and is only for preparation.

For other paths or without host Python, disable automatic discovery and choose
the matching backend's explicit read-only bind. Run **one** of these setup blocks:

```bash
export TAFFISH_METHYLDACKEL_RESOURCE_AUTO_MOUNT=0
export TAFFISH_CONTAINER_BACKEND=docker
export TAFFISH_DOCKER_RUN_ARGS="--volume '/data/shared tracks/ID:/methyldackel-resource:ro'"
```

```bash
export TAFFISH_METHYLDACKEL_RESOURCE_AUTO_MOUNT=0
export TAFFISH_CONTAINER_BACKEND=podman
export TAFFISH_PODMAN_RUN_ARGS="--volume '/data/shared tracks/ID:/methyldackel-resource:ro'"
```

```bash
export TAFFISH_METHYLDACKEL_RESOURCE_AUTO_MOUNT=0
export TAFFISH_CONTAINER_BACKEND=apptainer
export TAFFISH_APPTAINER_RUN_ARGS="--bind '/data/shared tracks/ID:/methyldackel-resource:ro'"
```

Then verify and use the same selected member:

```bash
taf-methyldackel methyldackel-resources verify /methyldackel-resource
taf-methyldackel MethylDackel extract \
  -M /methyldackel-resource/mappability.bw -o sample reference.fa sample.bam
```

SIGINT/SIGTERM stop the download and remove only the current owned staging files.
The private `.ID.download` cache remains for retrying the same command; its
persistent lock file is not a stale lock and must not be removed while a process
is running. Partial downloads resume only for the same recorded identity and
must pass the complete checksum before promotion. Old recovery stages, foreign
files, changed parents and symlinks are never recursively removed. A cleanup
failure is an error with retained recovery data. After a hard kill, bad checksum
or identity error, keep the diagnostic/cache, inspect it, and use a separate
clean parent if recovery is uncertain; do not blindly delete locks or force an
overwrite. `--dry-run` reports the peak-space estimate (roughly two payload
copies plus overhead). The reusable download cache may be removed manually
after successful verification and confirmation that no preparation is running.

#### Resource license boundary

The software's MIT license does not establish rights to third-party tracks.
The [Bismap project](https://bismap.hoffmanlab.org/) and
[data deposit](https://zenodo.org/records/800645) provide public downloads, but
the deposit's notes and rights field state different GPL versions. We do not
infer a specific license for every UCSC-hosted track from that inconsistency.
This image redistributes no Bismap data. Review the dataset terms and obtain any
needed permission before downloading, commercial use, or cross-user sharing;
`--accept-resource-terms` records an explicit user choice, not a new license grant.
Source URL, size and digest are fixed in the helper catalog and installed receipt.

</details>

<details>
<summary>Boundaries</summary>

- MethylDackel consumes BS-seq alignments; it does not verify that an input BAM
  was produced by a compatible bisulfite-aware aligner.
- The upstream `perRead` documentation warns that alignments spanning more than
  10 kb are not handled correctly in version 0.6.2. The fixed insert-size range
  described above is an additional limitation, not a solution for long reads.
- Methylation-bias trimming suggestions require visual and experimental review;
  the app does not choose biological cutoffs for the user.
- Smoke tests establish packaging integrity and representative execution, not
  scientific validity for a production dataset.

</details>

<details>
<summary>Testing</summary>

Build-time checks are tiny, deterministic and offline; full upstream and resource
regressions run outside the Dockerfile. Manifest smoke covers identity, all four
subcommands, native SVG output, immutable resources, and bigWig/BBM round trips.
The patches are included in the app source and recorded in
`/opt/methyldackel/share/doc/methyldackel/source.txt`. The write map is host output
directory for results, unique `/tmp` scratch for tests, explicit writable
resource-install bind for preparation, and read-only resource bind for analysis.
SVGs are upstream static images opened with an external browser/viewer; there is
no interactive report service, port or bundled desktop GUI. Release-specific
acceptance evidence belongs in the maintainer record, not terminal help.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: MIT.

The TAFFISH packaging files are Apache-2.0 licensed. MethylDackel remains under
its upstream MIT license, copied into the image. Upstream states that there is
no dedicated MethylDackel publication and asks users to cite the versioned
[MethylDackel repository](https://github.com/dpryan79/MethylDackel).

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
