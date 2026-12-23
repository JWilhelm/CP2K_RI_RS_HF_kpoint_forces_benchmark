#!/bin/bash
# One case: PBE start density once, then HSE06 forces and stress with the current CP2K master and with the pull
# request one after the other on the same nodes. Usage: sbatch -N <nodes> run_case.sbatch <case folder> "<versions>" <repetition>
#SBATCH -p normal --exclusive --ntasks-per-node=24 --cpus-per-task=8 --no-requeue
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
B=/path/to/benchmark
L=/path/to/libint
export CP2K_DATA_DIR=$B/source_master/data OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK OPENBLAS_NUM_THREADS=1
export OMP_PLACES=cores OMP_PROC_BIND=close OMP_STACKSIZE=256M
ulimit -s unlimited
run() { # version, input, output
  LD_LIBRARY_PATH=$B/runtime_$1:$L/lib:$LD_LIBRARY_PATH srun -c $SLURM_CPUS_PER_TASK --cpu-bind=cores $B/runtime_$1/cp2k.psmp -i $2 -o $3 < /dev/null
}
cd $B/cases/$1
[ -e pbe-RESTART.kp ] || run master pbe.inp pbe.out
for v in $2; do
  mkdir ${v}_N${SLURM_NNODES}_${SLURM_NTASKS_PER_NODE}x${SLURM_CPUS_PER_TASK}_rep$3 && cd ${v}_N${SLURM_NNODES}_${SLURM_NTASKS_PER_NODE}x${SLURM_CPUS_PER_TASK}_rep$3 && run $v ../hse.inp hse.out; cd $B/cases/$1
done
