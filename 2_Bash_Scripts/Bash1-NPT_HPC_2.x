#!/bin/bash

for COMP in 11n; do 
for COMP2 in G8; do
for COMP3 in DEG; do
for COMP4 in CHT; do

for FUEL in GAS; do 

for TEST in Saltwater; do

SYSTEM=$COMP.$COMP2.$COMP3.$FUEL.$TEST

cd $SYSTEM/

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

cd /BEST4F/Saltwater/502W/$SYSTEM

source /programs/AMBER/pmemd24/amber.sh 
export LD_LIBRARY_PATH=/programs/AMBER/pmemd24/lib:\$LD_LIBRARY_PATH

echo "Job running in directory: \$(pwd)"

prevset=67
prevdeci=00000
prevbox=67

for setnum in 66 65 64 63 62 61 60; do 
for deci in 75000 50000 25000 00000; do

mkdir Tense.\$setnum.\$deci
cd Tense.\$setnum.\$deci/

# CORRECTED: No backslash on $SYSTEM
cp ../Tense.\$prevset.\$prevdeci/$SYSTEM.tense.\$prevset.\$prevdeci.crd ../../StartCrds/$SYSTEM.tense.\$setnum.\$deci.crd

cat << E5OF > tense.\$setnum.\$deci.in
TI simulation
 &cntrl
   ntxo=1, imin=0, nstlim=100000, irest=1, ntx=5, dt=0.001, ntt=3, temp0=300.0,
   gamma_ln=2.0, ntc=2, ntf=2, ntb=2, ntp=2, baroscalingdir=3, taup=10.0,
   pres0=1.0, barostat=2, ioutfm=1, iwrap=1, ntwr=500, ntwx=500, ntpr=500,
 /
E5OF

# CORRECTED: No backslash on $SYSTEM
cp ../../StartCrds/$SYSTEM.tense.\$setnum.\$deci.crd ./$SYSTEM.start.crd

# CORRECTED: No backslash on $SYSTEM in the -p, -c, and -r flags
pmemd.cuda_SPFP -O -i tense.\$setnum.\$deci.in -o tense.\$setnum.\$deci.out -p ../../StartCrds/$SYSTEM.prmtop -c $SYSTEM.start.crd -r $SYSTEM.tense.\$setnum.\$deci.crd -AllowSmallBox -x mdcrd.nc

# CORRECTED: No backslash on $SYSTEM
cp $SYSTEM.tense.\$setnum.\$deci.crd ../../StartCrds/$SYSTEM.tense.\$setnum.\$deci.crd

# CORRECTED: No backslash on $SYSTEM
echo "ran tense for 100ps on $SYSTEM box \$setnum.\$deci"

prevset=\$setnum
prevdeci=\$deci
prevbox=\$setnum

cd ../
done
done
E60F

qsub $SYSTEM.NPT1.qs
cd ../
done
done
done
done
done
done
