# the images from ../public-tasks plus image-analysis libraries, so that no solver has to write a watershed by hand
FROM pt-base AS base
RUN PIP_CERT=/etc/ssl/certs/ca-certificates.crt pip install --no-cache-dir scikit-image==0.25.2 opencv-python-headless==4.12.0.88 tifffile imagecodecs
FROM pt-agent AS agent
USER root
RUN PIP_CERT=/etc/ssl/certs/ca-certificates.crt pip install --no-cache-dir scikit-image==0.25.2 opencv-python-headless==4.12.0.88
USER agent
