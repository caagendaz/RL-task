# base: analysis stack; agent: base + unmodified Claude Code CLI. Task data is mounted read-only, never baked in.
FROM python:3.12-slim-bookworm AS base
COPY extra-ca.crt /tmp/extra-ca.crt
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl procps less file build-essential && rm -rf /var/lib/apt/lists/* \
 && if [ -s /tmp/extra-ca.crt ]; then cat /tmp/extra-ca.crt >> /etc/ssl/certs/ca-certificates.crt; fi
RUN PIP_CERT=/etc/ssl/certs/ca-certificates.crt pip install --no-cache-dir scanpy==1.11.4 anndata==0.12.2 "numpy<2.3" "pandas<3" "scipy<1.17" \
      statsmodels scikit-learn igraph leidenalg harmonypy==0.0.10 pydeseq2 gseapy matplotlib

FROM base AS agent
ARG CC_VER=2.1.353
ARG NODE_VER=22.21.1
RUN curl -fsSL https://nodejs.org/dist/v${NODE_VER}/node-v${NODE_VER}-linux-x64.tar.gz | tar -xz --strip-components=1 -C /usr/local \
 && NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt npm install -g --no-fund --no-audit @anthropic-ai/claude-code@${CC_VER} \
 && npm cache clean --force >/dev/null 2>&1 \
 && useradd -m -u 1000 agent && mkdir -p /workspace/data /home/agent/.claude && chown -R agent:agent /workspace /home/agent
COPY proxy.py /opt/proxy.py
USER agent
WORKDIR /workspace
ENV DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
CMD ["sleep","infinity"]
