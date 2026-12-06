methyldackel 0.6.2-r1

Purpose:
  Run MethylDackel 0.6.2 for methylation extraction and diagnostics from
  coordinate-sorted bisulfite-sequencing BAM or CRAM alignments.

Usage:
  taf-methyldackel MethylDackel extract [options] reference.fa sample.bam
  taf-methyldackel MethylDackel mbias [options] reference.fa sample.bam prefix
  taf-methyldackel MethylDackel mergeContext [options] reference.fa input.bedGraph
  taf-methyldackel MethylDackel perRead [options] reference.fa sample.bam

Common workflows:
  taf-methyldackel MethylDackel extract -o sample reference.fa sample.bam
  taf-methyldackel MethylDackel extract --CHG --CHH --mergeContext -@ 8 \
    -o sample reference.fa sample.bam
  taf-methyldackel MethylDackel mbias reference.fa sample.bam sample
  taf-methyldackel MethylDackel perRead -o sample.per-read.tsv reference.fa sample.bam

Packaged commands:
  MethylDackel             Upstream analysis with all four subcommands.
  methyldackel-resources   Explicit Bismap install/list/verify; see README setup.

Subcommands:
  extract         Write per-site or merged CpG/CHG/CHH methylation metrics.
  mbias           Write methylation-bias SVGs and/or tabular metrics.
  mergeContext    Merge single-cytosine bedGraph records by CpG/CHG context.
  perRead         Write per-read CpG methylation summaries.

Upstream help and version:
  taf-methyldackel -- --help
  taf-methyldackel -- --version
  taf-methyldackel MethylDackel extract --help
  taf-methyldackel MethylDackel mbias --help
  taf-methyldackel MethylDackel mergeContext --help
  taf-methyldackel MethylDackel perRead --help

Inputs and indexes:
  reference.fa    Reference FASTA matching the alignment.
  sample.bam      Coordinate-sorted and preferably indexed BS-seq BAM.
  sample.cram     Coordinate-sorted CRAM with a compatible reference.
  regions.bed     Optional inclusion regions for supported subcommands.
  mappability.bw  Optional Bismap-style mappability bigWig for extract -M.
  mappability.bbm Optional MethylDackel BBM mappability file for extract -B.

  Prebuild reference.fa.fai and sample.bam.bai for read-only mounts. HTSlib
  may create missing indexes only when the containing location is writable.
  No external database or reference bundle is included.

Key outputs:
  <prefix>_CpG.bedGraph       Default extract output.
  <prefix>_CHG.bedGraph       Optional CHG output.
  <prefix>_CHH.bedGraph       Optional CHH output.
  <prefix>_<strand>.svg       Default mbias strand plots.
  mergeContext/perRead output Standard output unless -o is supplied.

Resources and paths:
  Select a backend with TAFFISH_CONTAINER_BACKEND=docker, podman or apptainer;
  the wrapper supplies its backend-specific resource mounts automatically.
  Use -@ INT for upstream multithreading where the subcommand supports it.
  Bismap is optional; normal extraction does not download or need a database.
  Set TAFFISH_METHYLDACKEL_RESOURCE_ID for an installed member, or set
  TAFFISH_METHYLDACKEL_RESOURCE_PATH to its prepared root; mount is read-only.
  Use -M /methyldackel-resource/mappability.bw explicitly to select that track.
  Set TAFFISH_METHYLDACKEL_RESOURCE_AUTO_MOUNT=0 to use manual mounts instead.
  Downloads require --allow-network --accept-resource-terms; review README.
  Space paths need literal quotes, for example: -o '"sample output"'

Boundaries:
  This app does not include a bisulfite aligner, samtools, references, or a
  project-specific filtering policy.
  Upstream warns that perRead is incorrect for alignments spanning over 10 kb.
  This patched perRead accepts absolute BAM TLEN 0-2000 inclusive; upstream
  0.6.2 provides no perRead option to change those insert-size limits.
  Review mbias plots and filtering thresholds for each experiment.

Detailed documentation:
  https://github.com/taffish/methyldackel
  https://github.com/dpryan79/MethylDackel/blob/0.6.2/README.md

Wrapper options:
  taf-methyldackel --help       Show this TAFFISH help.
  taf-methyldackel --version    Show the TAFFISH wrapper version.
  taf-methyldackel --compile    Compile the TAFFISH wrapper.
  taf-methyldackel -- --help    Pass an option to default MethylDackel.

Notes:
  Use the explicit form "taf-methyldackel MethylDackel <subcommand> ..." so
  TAFFISH automatic command mode does not treat the subcommand as an executable.
