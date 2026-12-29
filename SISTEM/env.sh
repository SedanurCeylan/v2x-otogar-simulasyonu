# Bilgisayara gore yollar. ARACLAR: omnetpp-6.1 ve veins-veins-5.3.1 klasorlerinin bulundugu yer.
A="${ARACLAR:-$HOME/araclar}"
export OM="$A/omnetpp-6.1" V="$A/veins-veins-5.3.1"
export SUMO_HOME="${SUMO_HOME:-/Library/Frameworks/EclipseSUMO.framework/Versions/1.26.0/EclipseSUMO/share/sumo}"
export PATH="$OM/bin:$OM/.venv/bin:${SUMO_HOME%/share/sumo}/bin:/opt/homebrew/bin:$PATH"
export DYLD_LIBRARY_PATH="$OM/lib:$V/src" MPLCONFIGDIR="$PWD/.mpl" MPLBACKEND=Agg DISPLAY=${DISPLAY:-:0}
