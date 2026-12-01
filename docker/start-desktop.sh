
#!/usr/bin/env bash
set -e

# Start the virtual X display
Xvfb :0 -screen 0 1280x800x24 -ac &
export DISPLAY=:0

# Start the window manager
fluxbox &

# Start the VNC server
x11vnc \
    -display :0 \
    -forever \
    -shared \
    -rfbport 5901 \
    -nopw &
    
# Start the noVNC web interface
websockify \
    --web=/usr/share/novnc \
    6080 \
    localhost:5901 &

# Keep the container alive
wait
