#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=1   
#PBS -l walltime=00:20:00
#PBS -A Project
#PBS -o /BEST4F/Saltwater/502W/Analysis/Bash2Cpptraj4.OUT
#PBS -e /BEST4F/Saltwater/502W/Analysis/Bash2Cpptraj4.ERR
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

cpptraj -p ../../StartCrds/$SYSTEM.prmtop -y ../../$SYSTEM/NPT.10/mdcrd.nc -tl >$SYSTEM.cpptraj4.NPT10.out
cpptraj -p ../../StartCrds/$SYSTEM.prmtop -y ../../$SYSTEM/NPT.11/mdcrd.nc -tl >$SYSTEM.cpptraj4.NPT11.out
cpptraj -p ../../StartCrds/$SYSTEM.prmtop -y ../../$SYSTEM/NPT.12/mdcrd.nc -tl >$SYSTEM.cpptraj4.NPT12.out
cpptraj -p ../../StartCrds/$SYSTEM.prmtop -y ../../$SYSTEM/NPT.13/mdcrd.nc -tl >$SYSTEM.cpptraj4.NPT13.out
cpptraj -p ../../StartCrds/$SYSTEM.prmtop -y ../../$SYSTEM/NPT.14/mdcrd.nc -tl >$SYSTEM.cpptraj4.NPT14.out
cpptraj -p ../../StartCrds/$SYSTEM.prmtop -y ../../$SYSTEM/NPT.15/mdcrd.nc -tl >$SYSTEM.cpptraj4.NPT15.out
cpptraj -p ../../StartCrds/$SYSTEM.prmtop -y ../../$SYSTEM/NPT.16/mdcrd.nc -tl >$SYSTEM.cpptraj4.NPT16.out
cpptraj -p ../../StartCrds/$SYSTEM.prmtop -y ../../$SYSTEM/NPT.17/mdcrd.nc -tl >$SYSTEM.cpptraj4.NPT17.out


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
