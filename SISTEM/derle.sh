set -e
source env.sh
cd src
opp_makemake -f --deep -o otogar -O ../out -I"$V/src" -L"$V/src" '-lveins$(D)'
sed -i "" "s|^PROJECT_OUTPUT_DIR = .*|PROJECT_OUTPUT_DIR = ../out|" Makefile
gmake MODE=release -j5
# nohup DYLD_LIBRARY_PATH'i siler: libveins yolunu mutlak yap
install_name_tool -change ../out/clang-release/src/libveins.dylib "$V/out/clang-release/src/libveins.dylib" ../out/clang-release/otogar && codesign -f -s - ../out/clang-release/otogar
