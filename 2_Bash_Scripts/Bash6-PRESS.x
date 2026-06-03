#!/bin/bash

for COMP in 11n; do 
for COMP2 in G8; do
for COMP3 in DEG; do
for COMP4 in CHT; do

for FUEL in GAS; do 

for TEST in Saltwater; do

SYSTEM=$COMP.$COMP2.$COMP3.$FUEL.$TEST

cd $SYSTEM

cat << E5OF > $SYSTEM.run.qs
#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=4:nmlas=4
#PBS -l walltime=07:45:00
#PBS -A Project
#PBS -o /BEST4F/Saltwater/502W/$SYSTEM/Bash6.OUT
#PBS -e /BEST4F/Saltwater/502W/$SYSTEM/Bash6.ERR
#PBS -q standard
#PBS -N $SYSTEM
#PBS -V

module purge
module load gcc
module load nvidia
cd /BEST4F/Saltwater/502W/$SYSTEM/
source /AMBER/pmemd24/amber.sh 
export LD_LIBRARY_PATH=/AMBER/pmemd24/lib:$LD_LIBRARY_PATH


for NVT in 11 12; do

mkdir PRESS.\$NVT
cp NVT.\$NVT/$SYSTEM.nvt.\$NVT.crd PRESS.\$NVT/$SYSTEM.start.crd
cd PRESS.\$NVT
cat << E4OF > PRESS.in
Basic0 simulation
 &cntrl
   ntxo=1, imin = 0, nstlim = 1000000, irest = 1, ntx = 5, dt = 0.001,
   ntt = 3, temp0 = 300.0, gamma_ln = 2.0, 
   ntc = 2, ntf = 2,
   ntb=2, ntp=2, baroscalingdir=1, taup=10.0, pres0=-450.0, barostat=2,
   ioutfm = 1, iwrap = 1,
   ntwx = 5000, ntpr = 5000, ntwr=5000,
 /
E4OF


pmemd.cuda_SPFP -O -i PRESS.in -o PRESS.out -p ../../StartCrds/$SYSTEM.prmtop -c $SYSTEM.start.crd -r $SYSTEM.PRESS.crd -x mdcrd.nc -AllowSmallBox

echo "ran PRESS on $SYSTEM box \$NVT"

cd ../

done

E5OF

qsub $SYSTEM.run.qs


cd ../

done
done
done
done
done
done

