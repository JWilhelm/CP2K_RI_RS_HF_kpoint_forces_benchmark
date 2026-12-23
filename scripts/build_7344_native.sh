#!/bin/bash
# Build one source tree on the Otus login node. Usage: build_7344.sh <tag> <ncores>; tree source_<tag>, result runtime_<tag>
set -eo pipefail
T=$1; V=${1%_native}; B=/path/to/benchmark
L=/path/to/libint
[ -e $B/runtime_$T ] && { echo "runtime_$T exists"; exit 1; }
source /etc/profile >/dev/null 2>&1 || true
module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
G=/opt/software/pc2/EB-SW/software/GCCcore/14.3.0/bin
export PATH=/opt/software/pc2/EB-SW/software/CMake/4.0.3-GCCcore-14.3.0/bin:$G:$PATH
export PYTHONPATH=/opt/software/pc2/SPACK/spack/opt/spack/linux-zen4/py-fypp-3.2-4ekmxj62sneeumdl3mvuwewryxu7yony/lib/python3.13/site-packages
export TMPDIR=$B/tmp_$T; mkdir -p $TMPDIR; cd $B
S=source_$V; D=build_$T
cmake -S $S -B $D -DCMAKE_BUILD_TYPE=Release -DCP2K_USE_MPI=ON -DCP2K_USE_LIBXC=ON -DCP2K_USE_LIBINT2=ON \
  -DLibint2_DIR=$L/lib/cmake/libint2 -DCP2K_LIBINT2_MOD_FILE=$L/include/libint_f.mod \
  -DCP2K_USE_SPGLIB=ON -DSpglib_DIR=/opt/software/pc2/SPACK/spack/opt/spack/linux-zen5/spglib-2.7.0-gss2ebe26lxrzegrnxg7pip5x452axam/lib64/cmake/Spglib \
  -Dwignernj_DIR=/path/to/wignernj/lib/cmake/wignernj \
  -DCMAKE_C_COMPILER=$G/gcc -DCMAKE_CXX_COMPILER=$G/g++ -DCMAKE_Fortran_COMPILER=$G/gfortran -DCMAKE_Fortran_FLAGS="-ffree-line-length-none -march=native" > configure_$T.log 2>&1
nice -n 10 cmake --build $D --target cp2k-bin -j $2 > build_$T.log 2>&1 || { echo BUILD_FAIL; exit 1; }
mkdir runtime_$T; cp $D/bin/cp2k.psmp $D/src/libcp2k.so.* runtime_$T/
{ git -C $S log --oneline -2; git -C $S status --short | head; } > runtime_$T/SOURCE
echo BUILD_OK
