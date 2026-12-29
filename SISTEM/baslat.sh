set -e
source env.sh
export ROTA=${ROTA:-rotalar_yogun.rou.xml}
echo "OMNeT++ 6.1 • Veins 5.3.1 • SUMO 1.26 | Deney aralığı 600–1200 s"
if ! /opt/X11/bin/xdpyinfo >/dev/null 2>&1; then
  ekran=$((100 + RANDOM % 400))
  export DISPLAY="127.0.0.1:$ekran"
  export XAUTHORITY=$(mktemp)
  /opt/X11/bin/xauth -f "$XAUTHORITY" add "$DISPLAY" . "$(openssl rand -hex 16)"
  /Applications/Utilities/XQuartz.app/Contents/MacOS/X11.bin ":$ekran" +extension GLX +iglx -nolisten unix -listen tcp -auth "$XAUTHORITY" >x.log 2>&1 &
  pid=$!; disown "$pid"
  trap 'kill "$pid" 2>/dev/null || true; pkill -f "X11.bin :$ekran " 2>/dev/null; sleep 1; pkill -9 -f "X11.bin :$ekran " 2>/dev/null || true; unlink "$XAUTHORITY"' EXIT
  for t in {1..30}; do
    /opt/X11/bin/xdpyinfo >/dev/null 2>&1 && break
    sleep 0.5
  done
  /opt/X11/bin/xdpyinfo >/dev/null 2>&1 || { echo "XQuartz açılamadı. VIDEOLAR klasöründeki videoları kullanabilirsiniz."; exit 1; }
fi
python kos.py "$1"
