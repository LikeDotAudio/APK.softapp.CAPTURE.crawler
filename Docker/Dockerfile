# Worker-CRAWLER — the crawl pipeline as a worker on the bus (LOOSE-workers-convert-rest).
#   docker compose -f 'PODS/POD.workers/Docker/docker-compose.yml' up -d --build crawler
#   docker compose -f 'PODS/POD.THIN/Softapps/CAPTURE/CAPTURE.crawler/Docker/docker-compose.yml' build
#
# THE BUILD CONTEXT IS THIS REPOSITORY (`context: ..` in the compose file
#    beside this one), not the APK.audio root: the root's .dockerignore keeps
#    every PODS/POD.THIN/Softapps/**/*.py out of root-context builds
#    (PLAN-3422.01 — softapp Python is never served), and a worker builds from
#    its own repository anyway, so one tool's build never touches another's.
#
# THE RUNNER BY TAG. The Python runner (apk_plugin_runner, the twin of the
#    crate the Rust workers link) comes from the public APK.plugin.SDK at a
#    tag, as the Rust workers' Cargo.lock pins it; `runner/python` there is
#    DISCOVERY.Engine/SRC/RUNNER/python as published, `contracts/python` the
#    monorepo's contracts/python. Tags never move; the
#    commit is checked so a re-pointed tag fails the build, not the bench.
#
# ONLY THE PIPELINE. SRC/src/ holds the Tk GUI and its tabs too; the image takes
#    the six modules the crawl runs on (none imports Tk) and SRC/worker/, at the
#    same src/ + worker/ layout under /opt/apk/crawler that SRC/ has. No pip: the
#    pipeline is standard library, and python3-paho-mqtt is Debian's.

# ---------- the runner, from the SDK ----------
FROM debian:bookworm-slim AS sdk
ARG SDK=https://github.com/LikeDotAudio/APK.plugin.SDK
ARG SDK_TAG=sdk-v2.5
ARG SDK_COMMIT=24496d9ecfd4376c404b71ceb6e05bee8ad805b0
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && git clone --quiet --depth 1 --branch "$SDK_TAG" "$SDK" /sdk \
 && test "$(git -C /sdk rev-parse HEAD)" = "$SDK_COMMIT" \
 && mkdir -p /out \
 && mkdir -p /out/runner \
 && for m in apk_plugin_runner apk_plugin_api apk_plugin_panels; do \
      if [ -d "/sdk/runner/python/$m" ]; then cp -r "/sdk/runner/python/$m" /out/runner/; \
      else cp "/sdk/runner/python/$m.py" /out/runner/; fi; done \
 && find /out/runner -name __pycache__ -prune -exec rm -rf {} + \
 && cp /sdk/runner/python/apk_plugin_health.py /out/ \
 && cp -r /sdk/contracts/python/apkaudio_contracts /out/apkaudio_contracts \
 && rm -rf /out/apkaudio_contracts/__pycache__

# ---------- runtime ----------
FROM debian:bookworm-slim
# python3-paho-mqtt is 1.6 on bookworm; the runner speaks 1.x and 2.x.
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-paho-mqtt \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin worker
# The runner as the tag holds it: a module (≤ sdk-v2.4) or the package it became in
# the RUNNER split (DISCOVERY.Engine c6ee212, ROAD-3775) — staged in /out/runner either way.
COPY --from=sdk /out/runner/ /opt/apk/runner/
# contracts/python from the same tag (sdk-v0.9 is the first to ship it), so
# incoming/api reports a contract_version instead of null (PLAN-3432.01).
COPY --from=sdk /out/apkaudio_contracts /opt/apk/runner/apkaudio_contracts
# The healthcheck under the name the compose file calls, as Dockerfile.python installs it.
COPY --from=sdk /out/apk_plugin_health.py /usr/local/bin/apk-plugin-health
RUN chmod 755 /usr/local/bin/apk-plugin-health
COPY ["SRC/src/__init__.py", "SRC/src/crawler_module.py", "SRC/src/saver_module.py", "SRC/src/extractor_module.py", \
      "SRC/src/file_processor_module.py", "SRC/src/utils_module.py", "/opt/apk/crawler/src/"]
# agent.toml beside config.ini: the runner reads it there (manifest="agent.toml").
COPY ["SRC/worker/apk_worker_crawler.py", "SRC/worker/crawl_job.py", "SRC/worker/config.ini", "SRC/worker/agent.toml", "/opt/apk/crawler/worker/"]
# The root is read-only (compose): no .pyc is written; output unbuffered for `docker logs`.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/opt/apk/runner
# Not root: the worker opens no port and touches no device.
USER worker
WORKDIR /tmp
ENTRYPOINT ["python3", "/opt/apk/crawler/worker/apk_worker_crawler.py"]
