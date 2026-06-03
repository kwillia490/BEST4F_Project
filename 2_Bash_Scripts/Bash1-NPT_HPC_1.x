#!/bin/bash

mkdir StartCrds

for COMP in 11n; do 
for COMP2 in G8; do
for COMP3 in DEG; do
for COMP4 in CHT; do

for FUEL in GAS; do 

for TEST in Saltwater; do

SYSTEM=$COMP.$COMP2.$COMP3.$FUEL.$TEST

cd $SYSTEM/

mkdir Tense.67.00000
cp $SYSTEM.prmtop Tense.67.00000/$SYSTEM.prmtop
cp $SYSTEM.prmtop ../StartCrds/$SYSTEM.prmtop
cp $SYSTEM.nvt2.crd Tense.67.00000/$SYSTEM.tense.67.00000.crd
cp $SYSTEM.nvt2.crd ../StartCrds/$SYSTEM.tense.67.00000.crd

cat << E60F > $SYSTEM.NPT1.qs

#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=4:nmlas=4
#PBS -l walltime=01:00:00
#PBS -A Project
#PBS -o /BEST4F/Saltwater/502W/$SYSTEM/Bash1.OUT
#PBS -e /BEST4F/Saltwater/502W/$SYSTEM/Bash1.ERR
#PBS -q debug
#PBS -N $SYSTEM
#PBS -V

module purge
module load gcc
module load nvidia
cd /BEST4F/Saltwater/502W/$SYSTEM/
#source /programs/AMBER/ambertools25/amber.sh
source /programs/AMBER/pmemd24/amber.sh 
export LD_LIBRARY_PATH=/programs/AMBER/pmemd24/lib:$LD_LIBRARY_PATH

cd Tense.67.00000

cat << E4OF > tense.67.00000.in
Basic0 simulation
 &cntrl
   ntxo=1, imin = 0, nstlim = 100000, irest = 1, ntx = 5, dt = 0.001,
   ntt = 3, temp0 = 300.0, gamma_ln = 2.0, 
   ntc = 2, ntf = 2,
   ntb = 2, ntp=2, baroscalingdir=3, taup=10.0, pres0=1.0, barostat=2, 
   ioutfm = 1, iwrap = 1,
   ntwr = 500, ntwx = 500, ntpr = 500,
 /
E4OF
#cp ../StartCrds/$SYSTEM.tense.67.00000.crd ./$SYSTEM.start.crd
cp $SYSTEM.tense.67.00000.crd $SYSTEM.start.crd
#export CUDA_VISIBLE_DEVICES=1

pmemd.cuda_SPFP -O -i tense.67.00000.in -o tense.67.00000.out -p $SYSTEM.prmtop -c $SYSTEM.start.crd -r $SYSTEM.tense.67.00000.crd -ref ../../StartCrds/$SYSTEM.tense.67.00000.crd -AllowSmallBox -x mdcrd.nc

### --- DAISY-CHAIN LOGIC ADDED HERE --- ###

# Check if the simulation output file was successfully created
if [ -f "$SYSTEM.tense.67.00000.crd" ]; then
    echo "Initial step successful. Submitting the looping script."
    
    # Define the full path to the second script
    LOOPS_SCRIPT_PATH="/BEST4F/Saltwater/502W/Bash1-NPT_HPC_2.x"
    
    # Submit the next script, passing the SYSTEM variable to it.
    qsub -A Project -q debug -l select=1:ncpus=92:mpiprocs=4:nmlas=4 -l walltime=01:00:00 \$LOOPS_SCRIPT_PATH
else
    echo "ERROR: Initial step failed. Output coordinate file not found. Aborting chain."
fi

cd ../

/
E60F

qsub $SYSTEM.NPT1.qs

cd ../
done
done
done
done
done
done

