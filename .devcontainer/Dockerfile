FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# The upstream image may include an optional Yarn apt source whose signing key
# is not present. Yarn is not required by this Python/Godot workstation.
RUN find /etc/apt/sources.list.d -maxdepth 1 -type f \\
      \\( -iname '*yarn*.list' -o -iname '*yarn*.sources' \\) -delete \\
    && apt-get update \\
    && apt-get install -y --no-install-recommends \\
       ffmpeg \\
       fonts-dejavu-core \\
    && apt-get clean \\
    && rm -rf /var/lib/apt/lists/*

WORKDIR /workspaces/roblox-ai-content-factory
