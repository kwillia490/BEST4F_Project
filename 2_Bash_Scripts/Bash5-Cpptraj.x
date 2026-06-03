#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=1   
#PBS -l walltime=00:45:00
#PBS -A Project
#PBS -o /BEST4F/Saltwater/502W/Bash5.OUT
#PBS -e /BEST4F/Saltwater/502W/Bash5.ERR
#PBS -q debug
#PBS -N cpptraj
#PBS -V

module purge
module load gcc
module load nvidia
cd /BEST4F/Saltwater/502W/
source /AMBER/pmemd24/amber.sh 
source /amber24_src/AmberTools/src/cpptraj/cpptraj.sh
export LD_LIBRARY_PATH=/AMBER/pmemd24/lib:$LD_LIBRARY_PATH

for COMP in 11n; do 
for COMP2 in G8; do
for COMP3 in DEG; do
for COMP4 in CHT; do

for FUEL in GAS; do 

for TEST in Saltwater; do

SYSTEM=$COMP.$COMP2.$COMP3.$FUEL.$TEST

cd $SYSTEM

mkdir NVT.21
cd NVT.21

cat << E4OF > cpptraj.in
parm ../../StartCrds/$SYSTEM.prmtop
trajin ../NVT.11/$SYSTEM.nvt.11.crd 

autoimage :7000
autoimage :WAT

box x 60 y 60 z 200

trajout $SYSTEM.nvt.21.crd restart

E4OF

cpptraj < cpptraj.in > cpptraj.out

echo "Done running system $SYSTEM"

cd ../
cd ../

done
done
done
done
done
done
