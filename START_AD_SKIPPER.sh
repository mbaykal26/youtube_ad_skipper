#!/bin/bash
export DISPLAY=:0
export XAUTHORITY=/home/baykal/.Xauthority
export HOME=/home/baykal
export WAYLAND_DISPLAY=wayland-0
export XDG_RUNTIME_DIR=/run/user/1000
export PATH=/usr/bin:/usr/local/bin:/bin:$PATH
/home/baykal/projects/youtube_ad_skipper/venv/bin/python -B -u /home/baykal/projects/youtube_ad_skipper/ad_skipper.py --debug
