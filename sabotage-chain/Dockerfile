# Sabotage-chain pilot image. Three targets:
#   base    : pinned python stack (what the agent gets to analyse with)
#   builder : public data, the four episodes, truth, calibration, grader (never given to the agent)
#   agent   : base + unmodified Claude Code CLI, nothing else
FROM ubuntu:24.04 AS base
ARG MM_VER=2.0.5-0
COPY extra-ca.crt /tmp/extra-ca.crt
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl bzip2 procps less file && rm -rf /var/lib/apt/lists/* \
 && if [ -s /tmp/extra-ca.crt ]; then cat /tmp/extra-ca.crt >> /etc/ssl/certs/ca-certificates.crt; fi \
 && curl -fsSL -o /usr/local/bin/micromamba https://github.com/mamba-org/micromamba-releases/releases/download/${MM_VER}/micromamba-linux-64 \
 && chmod +x /usr/local/bin/micromamba \
 && micromamba create -y -q -r /opt/mm -n sc -c conda-forge \
      python=3.12 numpy=2.2 pandas=2.2 scipy=1.15 statsmodels=0.14 scikit-learn=1.6 nodejs=22 \
 && micromamba clean -a -y -q
ENV PATH=/opt/mm/envs/sc/bin:$PATH

FROM base AS builder
COPY . /sc
RUN CURL_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt bash /sc/fetch_data.sh /data
RUN python3 /sc/build/make_episodes.py /data /ep /truth \
 && (cd /ep && md5sum -c --quiet /sc/expected_episode_md5.txt) \
 && mkdir -p /cal && cp -rs /ep/ep1_clean /cal/ep1 && python3 /sc/gold/gold.py /cal/ep1 \
 && python3 /sc/build/calibrate.py /cal/ep1/gold_work /data/cell_reference_betas.tsv.gz /truth/common.npz \
 && mkdir /st && python3 /sc/grader/selftest.py /ep /truth /st && rm -rf /st /cal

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
