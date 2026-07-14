methyldackel 0.6.1-r1

Purpose:
  Run MethylDackel 0.6.1 for methylation extraction and diagnostics from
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

Packaged command:
  MethylDackel    Upstream 0.6.1 executable with all four subcommands.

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

Platform and resources:
  Native linux/amd64 and linux/arm64 images are provided.
  Use -@ INT for upstream multithreading where the subcommand supports it.
  HTSlib/libcurl URL access is available; network and credentials are managed
  by the user. Package smoke tests do not require network access.

Boundaries:
  This app does not include a bisulfite aligner, samtools, references, or a
  project-specific filtering policy.
  Upstream warns that perRead is incorrect for alignments spanning over 10 kb.
  Review mbias plots and filtering thresholds for each experiment.

Detailed documentation:
  https://github.com/taffish/methyldackel
  https://github.com/dpryan79/MethylDackel/blob/0.6.1/README.md

Wrapper options:
  taf-methyldackel --help       Show this TAFFISH help.
  taf-methyldackel --version    Show the TAFFISH wrapper version.
  taf-methyldackel --compile    Compile the TAFFISH wrapper.
  taf-methyldackel -- --help    Pass an option to default MethylDackel.

Notes:
  Use the explicit form "taf-methyldackel MethylDackel <subcommand> ..." so
  TAFFISH automatic command mode does not treat the subcommand as an executable.
