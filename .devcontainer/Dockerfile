FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# Yarn is not required; remove its optional apt source if its signing key is absent.
RUN find /etc/apt/sources.list.d -maxdepth 1 -type f -iname '*yarn*' -delete && apt-get update && apt-get install -y --no-install-recommends ffmpeg fonts-dejavu-core && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /workspaces/roblox-ai-content-factory
