# Large-scale reanalysis task images. Build context is the reanalysis-large/ folder. Three targets:
#   base    : pinned sequencing and statistics tools
#   builder : base + task, key, reference solution, grader and the data fetcher (never given to the agent)
#   agent   : base + unmodified Claude Code CLI, nothing else
FROM ubuntu:24.04 AS base
ARG MM_VER=2.0.5-0
COPY harness/extra-ca.crt /tmp/extra-ca.crt
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl bzip2 procps less file pigz && rm -rf /var/lib/apt/lists/* \
 && if [ -s /tmp/extra-ca.crt ]; then cat /tmp/extra-ca.crt >> /etc/ssl/certs/ca-certificates.crt; fi \
 && curl -fsSL -o /usr/local/bin/micromamba https://github.com/mamba-org/micromamba-releases/releases/download/${MM_VER}/micromamba-linux-64 \
 && chmod +x /usr/local/bin/micromamba \
 && micromamba create -y -q -r /opt/mm -n seq -c conda-forge -c bioconda \
      sra-tools=3.4.1 fastp=1.4.0 hisat2=2.2.3 samtools=1.25 subread=2.1.1 \
      r-base=4.4 bioconductor-deseq2=1.46.0 r-jsonlite \
      python=3.12 numpy pandas scipy nodejs=22 \
 && micromamba clean -a -y -q
ENV PATH=/opt/mm/envs/seq/bin:$PATH
RUN Rscript -e 'suppressMessages(library(DESeq2)); cat("DESeq2", as.character(packageVersion("DESeq2")), "\n")' \
 && hisat2 --version | head -1 && featureCounts -v 2>&1 | tail -1 && fasterq-dump --version | tail -2 | head -1

FROM base AS builder
COPY task /bench/task
COPY ref /bench/ref
COPY key.json spec.json grade.py /bench/
COPY harness/fetch.sh harness/reads.tsv /bench/harness/

FROM base AS agent
ARG CC_VER=2.1.353
RUN SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt \
    npm install -g --no-fund --no-audit @anthropic-ai/claude-code@${CC_VER} && npm cache clean --force >/dev/null 2>&1 \
 && (userdel -r ubuntu 2>/dev/null || true) && useradd -m -u 1000 agent && mkdir -p /work /home/agent/.claude && chown -R agent:agent /work /home/agent
COPY harness/proxy.py /opt/proxy.py
USER agent
WORKDIR /work
ENV DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
CMD ["sleep","infinity"]
