#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=1   
#PBS -l walltime=00:20:00
#PBS -A Project
#PBS -o Antechamber.OUT
#PBS -e Antechamber.ERR
#PBS -q debug
#PBS -N cpptraj
#PBS -V

module purge
module load gcc
module load nvidia
module load openmpi
cd Antechamber
source /AMBER/pmemd24/amber.sh 
source /amber24_src/AmberTools/src/cpptraj/cpptraj.sh
export LD_LIBRARY_PATH=/AMBER/pmemd24/lib:$LD_LIBRARY_PATH


for COMP in CB; do 

SYSTEM=$COMP_RESP

mkdir Antechamber.$SYSTEM
cd Antechamber.$SYSTEM

cat << E4OF > antechamber.in
#Three-Letter-Code must be user specified. 

antechamber -fi gout -fo prepi -c resp -i $SYSTEM.log -o $COMP.prepi -rn Three-Letter-Code -at GAFF2 -pf y

antechamber -fi gout -fo pdb -c resp -i $SYSTEM.log -o $COMP.pdb -rn Three-Letter-Code -at GAFF2 -pf y

parmchk2 -i $COMP.prepi -f prepi -o $COMP.frcmod

E4OF

cpptraj < cpptraj3.in > cpptraj3.out &

echo "Started running system $SYSTEM"

cd ../

done

wait

echo "Done running all systems"
