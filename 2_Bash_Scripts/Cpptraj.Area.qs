#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=1   
#PBS -l walltime=00:20:00
#PBS -A Project
#PBS -o /BEST4F/Saltwater/502W/Analysis/Bash2Cpptraj3.OUT
#PBS -e /BEST4F/Saltwater/502W/Analysis/Bash2Cpptraj3.ERR
#PBS -q debug
#PBS -N cpptraj
#PBS -V

module purge
module load gcc
module load nvidia
module load openmpi
cd /BEST4F/Saltwater/502W/Analysis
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

#rm -rf Cpptraj.$SYSTEM.NVT.11
#mkdir Cpptraj.$SYSTEM.NVT.11
cd Cpptraj.$SYSTEM.NVT.11

cat << E4OF > cpptraj3.in
parm ../../StartCrds/$SYSTEM.prmtop
trajin ../../$SYSTEM/NPT.10/mdcrd.nc lastframe #1 1000 10
trajin ../../$SYSTEM/NPT.11/mdcrd.nc lastframe #1 1000 10
trajin ../../$SYSTEM/NPT.12/mdcrd.nc lastframe #1 1000 10
trajin ../../$SYSTEM/NPT.13/mdcrd.nc lastframe #1 1000 10
trajin ../../$SYSTEM/NPT.14/mdcrd.nc lastframe #1 1000 10
trajin ../../$SYSTEM/NPT.15/mdcrd.nc lastframe #1 1000 10
trajin ../../$SYSTEM/NPT.16/mdcrd.nc lastframe #1 1000 10
trajin ../../$SYSTEM/NPT.17/mdcrd.nc lastframe #1 1000 10

#box getbox out boxdimension.$SYSTEM.dat
trajout $SYSTEM.npt10.pdb pdb start 1 stop 1
trajout $SYSTEM.npt11.pdb pdb start 2 stop 2
trajout $SYSTEM.npt12.pdb pdb start 3 stop 3
trajout $SYSTEM.npt13.pdb pdb start 4 stop 4
trajout $SYSTEM.npt14.pdb pdb start 5 stop 5
trajout $SYSTEM.npt15.pdb pdb start 6 stop 6
trajout $SYSTEM.npt16.pdb pdb start 7 stop 7
trajout $SYSTEM.npt17.pdb pdb start 8 stop 8


E4OF

cpptraj < cpptraj3.in > cpptraj3.out &

echo "Started running system $SYSTEM"

cd ../

done
done
done
done
done
done

wait

echo "Done running all systems"
