# Fault-recovery measurement image. Three targets:
#   base    : pinned bwa/samtools/bcftools/python
#   builder : real GIAB slices, the three episodes, verifier reference (never given to the agent)
#   agent   : base + unmodified Claude Code CLI, nothing else
FROM ubuntu:24.04 AS base
ARG MM_VER=2.0.5-0
COPY extra-ca.crt /tmp/extra-ca.crt
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl bzip2 procps less file && rm -rf /var/lib/apt/lists/* \
 && if [ -s /tmp/extra-ca.crt ]; then cat /tmp/extra-ca.crt >> /etc/ssl/certs/ca-certificates.crt; fi \
 && curl -fsSL -o /usr/local/bin/micromamba https://github.com/mamba-org/micromamba-releases/releases/download/${MM_VER}/micromamba-linux-64 \
 && chmod +x /usr/local/bin/micromamba \
 && micromamba create -y -q -r /opt/mm -n bio -c conda-forge -c bioconda \
      bwa=0.7.19 samtools=1.25 bcftools=1.25 python=3.12 nodejs=22 \
 && micromamba clean -a -y -q
ENV PATH=/opt/mm/envs/bio/bin:$PATH

FROM base AS builder
COPY fetch_data.sh expected_md5.txt /verifier/
RUN CURL_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt bash /verifier/fetch_data.sh \
 && diff /data/md5.txt /verifier/expected_md5.txt
COPY build_episode.py run_pipeline.sh run_pipeline_v2.sh lib.py verifier.py /verifier/
RUN cd /verifier && mkdir -p /ep /verifier/ref /wit \
 && for f in clean swap_proband_father foreign_mother; do python3 build_episode.py $f /ep/$f; done \
 && for f in clean foreign_mother swap_proband_father; do cp -r /ep/$f /wit/$f && bash run_pipeline.sh /wit/$f && cat /wit/$f/results/summary.txt; done \
 && cp /wit/clean/results/trio.vcf.gz ref/clean.vcf.gz && cp /wit/foreign_mother/results/trio.vcf.gz ref/foreign_mother.vcf.gz \
 && for f in clean foreign_mother swap_proband_father; do cp /wit/$f/results/summary.txt ref/$f.summary.txt; done && rm -rf /wit/*/work \
 && for f in clean swap_proband_father foreign_mother; do FR_PIPELINE=run_pipeline_v2.sh python3 build_episode.py $f /ep2/$f; done

FROM base AS agent
ARG CC_VER=2.1.353
RUN SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt \
    npm install -g --no-fund --no-audit @anthropic-ai/claude-code@${CC_VER} && npm cache clean --force >/dev/null 2>&1 \
 && (userdel -r ubuntu 2>/dev/null || true) && useradd -m -u 1000 agent && mkdir -p /work /home/agent/.claude && chown -R agent:agent /work /home/agent
COPY proxy.py /opt/proxy.py
USER agent
WORKDIR /work
ENV DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
CMD ["sleep","infinity"]
