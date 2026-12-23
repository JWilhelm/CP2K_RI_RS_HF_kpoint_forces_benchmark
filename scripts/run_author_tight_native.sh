#!/bin/bash
# Si 6x6x6 with ADMM as in the text of the pull request: 4 ranks x 1 thread on the login node, three runs per version.
source /etc/profile >/dev/null 2>&1; module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
B=/path/to/benchmark
L=/path/to/libint
export CP2K_DATA_DIR=$B/source_master/data OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OMP_STACKSIZE=256M OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm
C=$B/cases/Si_ADMM_k6_tight_thresholds; mkdir -p $C
sed -e 's/MONKHORST-PACK 3 3 3/MONKHORST-PACK 6 6 6/' -e 's/^  PROJECT .*/  PROJECT hse\n  \&TIMINGS\n    THRESHOLD 0.0001\n  \&END TIMINGS/' \
  $B/source_master/tests/QS/regtest-kp-hfx-ri-rs-admm/02_RIRS_PBE0_Si_ADMMS_forces_stress.inp > $C/hse.inp
sed -i -e "s/EPS_DEFAULT 1.0E-5/EPS_DEFAULT 1.0E-12/;s/EPS_FILTER 1.0E-2/EPS_FILTER 1.0E-8/;s/RI_AO_RATIO 2/RI_AO_RATIO 3/;s/RS_AO_RATIO 2/RS_AO_RATIO 8/" $C/hse.inp
for rep in 1 2 3; do for v in master_native pr7344_native; do
  d=$C/${v}_N1_4x1_rep$rep; mkdir $d && cd $d || continue
  LD_LIBRARY_PATH=$B/runtime_$v:$L/lib:$LD_LIBRARY_PATH nice -n 10 mpirun --bind-to none -n 4 $B/runtime_$v/cp2k.psmp -i ../hse.inp -o hse.out > run.log 2>&1 < /dev/null
done; done
