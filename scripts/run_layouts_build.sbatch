#!/bin/bash
# HSE06 forces and stress of one case with several rank x thread layouts on one node, master and pull request in turn.
# Usage: sbatch run_layouts.sbatch <case folder> "<ranks>x<threads>:<repetition> ..." [_native]; needs pbe-RESTART.kp of run_case.sbatch
#SBATCH -p normal -N 1 --exclusive --ntasks-per-node=192 --cpus-per-task=1 --no-requeue
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
B=/path/to/benchmark
L=/path/to/libint
export CP2K_DATA_DIR=$B/source_master/data OPENBLAS_NUM_THREADS=1 OMP_PLACES=cores OMP_PROC_BIND=close OMP_STACKSIZE=256M
ulimit -s unlimited
for l in $2; do
  layout=${l%:*}; rep=${l#*:}; ranks=${layout%x*}; threads=${layout#*x}
  # the order of the two versions alternates between repetitions
  versions="master$3 pr7344$3"; [ $((rep % 2)) = 0 ] && versions="pr7344$3 master$3"
  for v in $versions; do
    d=$B/cases/$1/${v}_N1_${layout}_rep$rep; mkdir $d && cd $d || continue
    OMP_NUM_THREADS=$threads LD_LIBRARY_PATH=$B/runtime_$v:$L/lib:$LD_LIBRARY_PATH srun --exact -n $ranks -c $threads \
      --cpu-bind=cores $B/runtime_$v/cp2k.psmp -i ../hse.inp -o hse.out < /dev/null
  done
done
