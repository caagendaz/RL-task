# the base image from ../public-tasks plus the one library build.py needs to read R data files; the agent image is pt-agent, unchanged
FROM pt-base AS base
RUN PIP_CERT=/etc/ssl/certs/ca-certificates.crt pip install --no-cache-dir rdata==1.1.0
