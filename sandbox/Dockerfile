# Hermes publishes immutable release versions; track the tag via Dependabot.
FROM nousresearch/hermes-agent:v1.1.1

# Install OMH into its own environment, outside the mutable Hermes volume.
# Source: Oh My Hermes v7.0.0 (commit pinned).
RUN python3 -m venv /opt/omh \
    && /opt/omh/bin/python -m pip install --no-cache-dir "git+https://github.com/rlaope/oh-my-hermes.git@fd8ddafca4000ac8e3cbafcfc08610f1d5d9f7d0" \
    && ln -s /opt/omh/bin/omh /opt/hermes/bin/omh

ENV OMH_HOME=/opt/data/.omh
# Keep the upstream ENTRYPOINT: it initializes data ownership and drops privileges.
