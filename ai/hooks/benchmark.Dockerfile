FROM python:3.13.16-slim-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git ripgrep \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fsSLo /tmp/ast-grep.zip https://github.com/ast-grep/ast-grep/releases/download/0.51.3/app-aarch64-unknown-linux-gnu.zip \
    && python -m zipfile -e /tmp/ast-grep.zip /usr/local/bin && rm /tmp/ast-grep.zip \
    && chmod +x /usr/local/bin/ast-grep /usr/local/bin/sg \
    && curl -fsSLo /tmp/nvim.tar.gz https://github.com/neovim/neovim/releases/download/v0.12.6/nvim-linux-arm64.tar.gz \
    && tar -xzf /tmp/nvim.tar.gz -C /opt && rm /tmp/nvim.tar.gz \
    && pip install --no-cache-dir basedpyright==1.40.2 tiktoken==0.14.0

ADD codex-npm-linux-arm64-0.172.0.tgz /opt/codex/
ENV PATH=/opt/codex/package/vendor/aarch64-unknown-linux-musl/bin:/opt/nvim-linux-arm64/bin:$PATH
RUN codex --version | grep -Fx 'codex-cli 0.172.0' \
    && useradd -m -s /bin/bash benchmark \
    && install -d -m 0700 -o benchmark -g benchmark /home/benchmark/.codex

COPY repo /opt/benchmark
RUN git config --system --add safe.directory /opt/benchmark \
    && pip install --no-cache-dir /opt/benchmark/ai/agent-feedback \
    && ln -s /opt/benchmark/ai/token-profiler/token-count /opt/benchmark/ai/token-profiler/token-profiler /usr/local/bin/

ENV HOME=/home/benchmark CODEX_HOME=/home/benchmark/.codex
USER benchmark
WORKDIR /opt/benchmark
