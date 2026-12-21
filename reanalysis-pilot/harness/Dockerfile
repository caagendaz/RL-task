# Reanalysis pilot images. Build context is the reanalysis-pilot/ folder. Three targets:
#   base    : pinned R and Python analysis stack
#   builder : base + tasks, keys, reference solutions and grader (never given to the agent)
#   agent   : base + unmodified Claude Code CLI, nothing else
FROM ubuntu:24.04 AS base
ARG MM_VER=2.0.5-0
COPY harness/extra-ca.crt /tmp/extra-ca.crt
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl bzip2 procps less file && rm -rf /var/lib/apt/lists/* \
 && if [ -s /tmp/extra-ca.crt ]; then cat /tmp/extra-ca.crt >> /etc/ssl/certs/ca-certificates.crt; fi \
 && curl -fsSL -o /usr/local/bin/micromamba https://github.com/mamba-org/micromamba-releases/releases/download/${MM_VER}/micromamba-linux-64 \
 && chmod +x /usr/local/bin/micromamba \
 && micromamba create -y -q -r /opt/mm -n bio -c conda-forge \
      r-base=4.4 r-tidyverse r-lme4 r-lmertest r-car r-emmeans r-glmmtmb r-metafor r-minpack.lm r-readxl r-broom r-mumin \
      python=3.12 numpy pandas scipy statsmodels openpyxl nodejs=22 \
 && micromamba clean -a -y -q
ENV PATH=/opt/mm/envs/bio/bin:$PATH

FROM base AS builder
COPY tasks /bench/tasks
COPY ref /bench/ref
COPY grade.py /bench/grade.py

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
