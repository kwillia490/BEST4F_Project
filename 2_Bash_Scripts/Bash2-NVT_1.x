#!/bin/bash

for COMP in 11n; do 
for COMP2 in G8; do
for COMP3 in DEG; do
for COMP4 in CHT; do

for FUEL in GAS; do 

for TEST in Saltwater; do

SYSTEM=$COMP.$COMP2.$COMP3.$FUEL.$TEST

mkdir $SYSTEM
cd $SYSTEM

mkdir NVT.0
#cp ../StartCrds/$SYSTEM.prmtop NVT.0/
cp ../StartCrds/$SYSTEM.tense.60.00000.crd NVT.0/$SYSTEM.nvt.0.crd

for setnum in 1; do # 2 3 4 5 6; do # 7 8 9 10 11 12 13 14 15 16 17 18; do

mkdir NVT.$setnum
cd NVT.$setnum

let prevset=$setnum-1

cat << E4OF > nvt.$setnum.in
NVT simulation
 &cntrl
   imin = 0, nstlim = 2500000, irest = 0, ntx = 1, dt = 0.002, ntxo = 1,
   ntt = 3, temp0 = 300.0, gamma_ln=2.0, ig = -1,
   ntc = 2, ntf = 2,
   ntb = 1, ntp=0,
   ig = -1, iwrap = 1,
   ntwe = 50000, ntwx = 50000, ntpr = 50000, ntwr = 100000,
 /
E4OF


cat << E5OF > $SYSTEM.run.qs
#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=4:nmlas=4
#PBS -l walltime=23:45:00
#PBS -A Project
#PBS -o /BEST4F/Saltwater/502W/$SYSTEM/NVT.$setnum/Bash2.OUT
#PBS -e /BEST4F/Saltwater/502W/$SYSTEM/NVT.$setnum/Bash2.ERR
#PBS -q standard
#PBS -N $SYSTEM
#PBS -V

module purge
module load gcc
module load nvidia
cd /BEST4F/Saltwater/502W/$SYSTEM/NVT.$setnum/
source /programs/AMBER/pmemd24/amber.sh 
export LD_LIBRARY_PATH=/programs/AMBER/pmemd24/lib:$LD_LIBRARY_PATH

pmemd.cuda_SPFP -O -i nvt.$setnum.in -o nvt.$setnum.out -p ../../StartCrds/$SYSTEM.prmtop -c ../NVT.$prevset/$SYSTEM.nvt.$prevset.crd -r $SYSTEM.nvt.$setnum.crd -x mdcrd.nc

echo "ran nvt for 5 ns on $SYSTEM box $setnum"

E5OF

qsub $SYSTEM.run.qs


cd ../

done

cd ../
done
done
done
done
done
done
