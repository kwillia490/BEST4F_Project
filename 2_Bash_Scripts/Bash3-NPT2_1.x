#!/bin/bash

for COMP in 11n; do 
for COMP2 in G8; do
for COMP3 in DEG; do
for COMP4 in CHT; do

for FUEL in GAS; do 

for TEST in Saltwater; do

SYSTEM=$COMP.$COMP2.$COMP3.$FUEL.$TEST

cd $SYSTEM

mkdir NPT.5
#cp $SYSTEM.prmtop NPT.5/
cp NVT.1/$SYSTEM.nvt.1.crd NPT.5/$SYSTEM.npt.5.crd


cat << E5OF > $SYSTEM.run.qs
#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=4:nmlas=4
#PBS -l walltime=07:45:00
#PBS -A Project
#PBS -o /BEST4F/Saltwater/502W/$SYSTEM/Bash3.OUT
#PBS -e /BEST4F/Saltwater/502W/$SYSTEM/Bash3.ERR
#PBS -q standard
#PBS -N $SYSTEM
#PBS -V

module purge
module load gcc
module load nvidia
cd /BEST4F/Saltwater/502W/$SYSTEM/
source /programs/AMBER/pmemd24/amber.sh 
export LD_LIBRARY_PATH=/programs/AMBER/pmemd24/lib:$LD_LIBRARY_PATH


for setnum in 6 7 8 9 10; do # 7 8 9 10 11 12 13 14 15 16 17 18; do

mkdir NPT.\$setnum
cd NPT.\$setnum

let prevset=\$setnum-1

cat << E4OF > npt.\$setnum.in
NPT simulation
 &cntrl
   imin = 0, nstlim = 250000, irest = 0, ntx = 1, dt = 0.001, ntxo = 1,
   ntt = 3, temp0 = 300.0, gamma_ln=2.0, ig = -1,
   ntc = 2, ntf = 2,
   ntb = 2, ntp=2, baroscalingdir=3, taup=10.0, pres0=1.0, barostat=2,
   ig = -1, iwrap = 1,
   ntwe = 5000, ntwx = 5000, ntpr = 5000, ntwr = 10000,
 /
E4OF


pmemd.cuda_SPFP -O -i npt.\$setnum.in -o npt.\$setnum.out -p ../../StartCrds/$SYSTEM.prmtop -c ../NPT.\$prevset/$SYSTEM.npt.\$prevset.crd -r $SYSTEM.npt.\$setnum.crd -x mdcrd.nc

echo "ran npt for 025 ns on $SYSTEM box \$setnum"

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

