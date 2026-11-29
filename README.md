# Noctalia Synced Lyrics Plugin

[![CI](https://github.com/goatnath/noctalia-spotify-lyrics-widget/actions/workflows/ci.yml/badge.svg)](https://github.com/goatnath/noctalia-spotify-lyrics-widget/actions/workflows/ci.yml)

<p align="center">
  <img src="thumbnail.webp" alt="Noctalia Lyrics Widget Preview" width="750" />
</p>

https://github.com/user-attachments/assets/bae5a16c-3220-4033-aebd-21d9d99d6e0e


A seamless, time-synced scrolling lyrics panel for the Noctalia desktop shell. It integrates directly into your Noctalia bar and displays a beautifully formatted, auto-scrolling lyrics card when you click the track title or the optional `♫` icon.

## Why it's great
* **Zero Configuration:** No Spotify `sp_dc` cookies, API keys, or web scraping required! It pulls lyrics from public databases like LRCLIB and NetEase automatically.
* **Blazing Fast:** Uses a lightweight Python background daemon that fetches lyrics in parallel across multiple APIs and caches them to your disk so subsequent plays load instantly.
* **Native Shell Integration:** Doesn't feel like a clunky third-party app. It uses Noctalia's native declarative UI framework for buttery smooth, theme-aware rendering.

## Installation

Use Noctalia plugin API 24 or later. The `noctalia` and `playerctl` commands must be on PATH.

You can install everything with a single copy-paste command. Simply run the following block in your terminal. It will clone the repository to your Downloads folder and set up everything automatically:

```bash
# Move to Downloads and clone the repository
cd ~/Downloads
git clone https://github.com/goatnath/noctalia-spotify-lyrics-widget.git
cd noctalia-spotify-lyrics-widget

# 1. Install Dependencies
sudo pacman -S --noconfirm playerctl

# 2. Set up the Background Daemon
mkdir -p ~/.local/bin
cp spotify_lyrics_daemon.py ~/.local/bin/
chmod +x ~/.local/bin/spotify_lyrics_daemon.py

# Create a Python virtual environment to avoid PEP-668 system package errors
mkdir -p ~/.local/share/noctalia-lyrics-daemon
python3 -m venv ~/.local/share/noctalia-lyrics-daemon/venv
~/.local/share/noctalia-lyrics-daemon/venv/bin/pip install syncedlyrics

mkdir -p ~/.config/systemd/user
cat << 'EOF' > ~/.config/systemd/user/noctalia-lyrics.service
[Unit]
Description=Noctalia Lyrics Daemon
After=graphical-session.target

[Service]
ExecStart=%h/.local/share/noctalia-lyrics-daemon/venv/bin/python %h/.local/bin/spotify_lyrics_daemon.py
Restart=always

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now noctalia-lyrics.service

# 3. Enable the Noctalia Plugin
mkdir -p ~/.local/share/noctalia/plugins/spotify-lyrics
cp *.luau plugin.toml thumbnail.webp ~/.local/share/noctalia/plugins/spotify-lyrics/
cp -r translations ~/.local/share/noctalia/plugins/spotify-lyrics/
noctalia msg plugins enable goatnath/spotify-lyrics
systemctl --user restart noctalia-lyrics.service
```

## Open from the media widget

Add these settings to `~/.config/noctalia/config.toml` for a title-only media widget. The title scrolls on hover. Left-click opens lyrics and middle-click opens Noctalia's media controls.

```toml
[widget.media]
type = "media"
hide_artist = true
hide_when_no_media = true
min_length = 0
max_length = 330
title_scroll = "on_hover"

[widget.media.actions]
left = "panel-toggle goatnath/spotify-lyrics:lyrics-panel"
middle = "panel-toggle control-center media"
```

Keep `media` in the bar layout. The separate lyrics icon is optional. You can also open the panel with `noctalia msg panel-toggle goatnath/spotify-lyrics:lyrics-panel`.

Previous, play/pause and next control the player named by the lyrics daemon. The volume buttons adjust the desktop output. When upgrading, copy the updated daemon to the path in your service and restart it to enable transport controls.
