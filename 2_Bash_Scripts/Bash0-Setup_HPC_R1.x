#!/bin/bash

for COMP in 11n; do #CAP CBT CHT SBT 11n DEG G8; do # L42 BDO B8C; do 
for COMP2 in G8; do 
for COMP3 in DEG; do
for COMP4 in CHT;do
for FUEL in GAS; do 

SYSTEM=$COMP.$COMP2.$COMP3.$FUEL.Saltwater
rm -rf $SYSTEM
mkdir $SYSTEM
cd $SYSTEM

    if [ "$COMP" = CAP ];
    then
        quant=18
        phobic=2
        phillic=54
    elif [ "$COMP" = CBT ];
    then
        quant=10
        phobic=1
        phillic=60
    elif [ "$COMP" = CHT ];
    then
        quant=24
        phobic=67
        phillic=2
    elif [ "$COMP" = L42 ];
    then
        quant=16
        phobic=1
        phillic=57
    elif [ "$COMP" = SBT ];
    then
        quant=10
        phobic=1
        phillic=56
    elif [ "$COMP" = 11n ];
    then
        quant=3
        phobic=15
        phillic=120
    elif [ "$COMP" = DEG ];
    then
        quant=62
        phobic=1
        phillic=28
    elif [ "$COMP" = G8 ];
    then
        quant=34
        phobic=1
        phillic=38
    elif [ "$COMP" = BDO ];
    then
        quant=111
        phobic=1
        phillic=6
    fi

############################################

    if [ "$COMP2" = CAP ];
    then
        quant2=18
        phobic2=2
        phillic2=54
    elif [ "$COMP2" = CBT ];
    then
        quant2=29
        phobic2=1
        phillic2=60
    elif [ "$COMP2" = CHT ];
    then
        quant2=24
        phobic2=67
        phillic2=2
    elif [ "$COMP2" = L42 ];
    then
        quant2=5
        phobic2=1
        phillic2=57
    elif [ "$COMP2" = SBT ];
    then
        quant2=30
        phobic2=1
        phillic2=56
    elif [ "$COMP2" = V2F ];
    then
        quant2=3
        phobic2=1
        phillic2=425
    elif [ "$COMP2" = DEG ];
    then
        quant2=62
        phobic2=1
        phillic2=28
    elif [ "$COMP2" = G8 ];
    then
        quant2=11
        phobic2=1
        phillic2=38
    elif [ "$COMP2" = BDO ];
    then
        quant2=111
        phobic2=1
        phillic2=6
    fi

############################################

    if [ "$COMP3" = CAP ];
    then
        quant3=18
        phobic3=2
        phillic3=54
    elif [ "$COMP3" = CBT ];
    then
        quant3=29
        phobic3=1
        phillic3=60
    elif [ "$COMP3" = CHT ];
    then
        quant3=24
        phobic3=67
        phillic3=2
    elif [ "$COMP3" = L42 ];
    then
        quant3=16
        phobic3=1
        phillic3=57
    elif [ "$COMP3" = SBT ];
    then
        quant3=30
        phobic3=1
        phillic3=56
    elif [ "$COMP3" = V2F ];
    then
        quant3=3
        phobic3=1
        phillic3=425
    elif [ "$COMP3" = DEG ];
    then
        quant3=31
        phobic3=1
        phillic3=28
    elif [ "$COMP3" = G8 ];
    then
        quant3=11
        phobic3=1
        phillic3=38
    elif [ "$COMP3" = BDO ];
    then
        quant3=37
        phobic3=1
        phillic3=6
    fi

############################################

    if [ "$COMP4" = CAP ];
    then
        quant4=0
        phobic4=2
        phillic4=54
    elif [ "$COMP4" = CBT ];
    then
        quant4=0
        phobic4=1
        phillic4=60
    elif [ "$COMP4" = CHT ];
    then
        quant4=0
        phobic4=67
        phillic4=2
    elif [ "$COMP4" = L42 ];
    then
        quant4=0
        phobic4=1
        phillic4=57
    elif [ "$COMP4" = SBT ];
    then
        quant4=0
        phobic4=1
        phillic4=56
    elif [ "$COMP4" = V2F ];
    then
        quant4=0
        phobic4=1
        phillic4=425
    elif [ "$COMP4" = DEG ];
    then
        quant4=0
        phobic4=1
        phillic4=28
    elif [ "$COMP4" = G8 ];
    then
        quant4=0
        phobic4=1
        phillic4=38
    elif [ "$COMP4" = BDO ];
    then
        quant4=0
        phobic4=1
        phillic4=6
    fi

cat <<EOF > packmol.inp
seed -1

tolerance 2.1 
filetype pdb
output $SYSTEM.pdb

structure ../InpFiles/$COMP.pdb
  number $quant
  inside box 0. 0. 95. 66. 66. 145.
  atoms $phobic
    over plane 0. 0. 1. 119.
  end atoms
  atoms $phillic
    below plane 0. 0. 1. 121.
  end atoms
end structure

structure ../InpFiles/$COMP.pdb
  number $quant
  inside box 0. 0. 45. 66. 66. 85.
  atoms $phobic
    below plane 0. 0. 1. 61.
  end atoms
  atoms $phillic
    over plane 0. 0. 1. 59.
  end atoms
end structure

structure ../InpFiles/$COMP2.pdb
  number $quant2
  inside box 0. 0. 95. 66. 66. 145.
  atoms $phobic2
    over plane 0. 0. 1. 120.
  end atoms
  atoms $phillic2
    below plane 0. 0. 1. 120.
  end atoms
end structure

structure ../InpFiles/$COMP2.pdb
  number $quant2
  inside box 0. 0. 45. 66. 66. 85.
  atoms $phobic2
    below plane 0. 0. 1. 60.
  end atoms
  atoms $phillic2
    over plane 0. 0. 1. 60.
  end atoms
end structure

structure ../InpFiles/$COMP3.pdb
  number $quant3
  inside box 0. 0. 95. 66. 66. 145.
  atoms $phobic3
    over plane 0. 0. 1. 120.
  end atoms
  atoms $phillic3
    below plane 0. 0. 1. 120.
  end atoms
end structure

structure ../InpFiles/$COMP3.pdb
  number $quant3
  inside box 0. 0. 45. 66. 66. 85.
  atoms $phobic3
    below plane 0. 0. 1. 60.
  end atoms
  atoms $phillic3
    over plane 0. 0. 1. 60.
  end atoms
end structure

#structure ../InpFiles/$COMP4.pdb
#  number $quant4
#  inside box 0. 0. 95. 66. 66. 145.
#  atoms $phobic4
#    over plane 0. 0. 1. 120.
#  end atoms
#  atoms $phillic4
#    below plane 0. 0. 1. 120.
#  end atoms
#end structure

#structure ../InpFiles/$COMP4.pdb
#  number $quant4
#  inside box 0. 0. 45. 66. 66. 85.
#  atoms $phobic4
#    below plane 0. 0. 1. 60.
#  end atoms
#  atoms $phillic4
#    over plane 0. 0. 1. 60.
#  end atoms
#end structure

structure ../InpFiles/HEP.pdb
  number 44 
  inside box 0. 0. 145. 66. 66. 189.
end structure

structure ../InpFiles/HEP.pdb
  number 44
  inside box 0. 0. -10. 66. 66. 45.
end structure

structure ../InpFiles/ISO.pdb
  number 262 
  inside box 0. 0. 145. 66. 66. 189.
end structure

structure ../InpFiles/ISO.pdb
  number 262
  inside box 0. 0. -10. 66. 66. 45.
end structure

structure ../InpFiles/TOL.pdb
  number 163 
  inside box 0. 0. 145. 66. 66. 189.
end structure

structure ../InpFiles/TOL.pdb
  number 163
  inside box 0. 0. -10. 66. 66. 45.
end structure

structure ../InpFiles/MCH.pdb
  number 136 
  inside box 0. 0. 145. 66. 66. 189.
end structure

structure ../InpFiles/MCH.pdb
  number 136
  inside box 0. 0. -10. 66. 66. 45.
end structure

structure ../InpFiles/Na+.pdb
  number 60
  inside box 0. 0. 60. 66. 66. 120.
end structure

structure ../InpFiles/Mg.pdb
  number 7
  inside box 0. 0. 60. 66. 66. 120.
end structure

structure ../InpFiles/Ca.pdb
  number 1
  inside box 0. 0. 60. 66. 66. 120.
end structure

structure ../InpFiles/Cl.pdb
  number 68
  inside box 0. 0. 60. 66. 66. 120.
end structure

structure ../InpFiles/SO4.pdb
  number 4
  inside box 0. 0. 60. 66. 66. 120.
end structure

structure ../InpFiles/WAT.pdb
  number 7000
  inside box 0. 0. 60. 66. 66. 120.
end structure

add_amber_ter

nloop 10

maxit 20 

discale 1.0


EOF

cat << E2OF > tleap.in
verbosity 2

source leaprc.GLYCAM_06j-1
source leaprc.gaff2
source leaprc.water.tip4pew
LoadAmberParams frcmod.tip4pew
LoadAmberParams frcmod.ionsjc_tip4pew


LoadAmberParams ../InpFiles/$COMP.frcmod
LoadAmberParams ../InpFiles/$COMP2.frcmod
LoadAmberParams ../InpFiles/$COMP3.frcmod
LoadAmberParams ../InpFiles/$COMP4.frcmod

LoadAmberParams ../InpFiles/HEP.frcmod
LoadAmberParams ../InpFiles/ACE.frcmod
LoadAmberParams ../InpFiles/ETH.frcmod
LoadAmberParams ../InpFiles/ISO.frcmod
LoadAmberParams ../InpFiles/MCH.frcmod
LoadAmberParams ../InpFiles/TOL.frcmod
LoadAmberParams ../InpFiles/SO4.frcmod


LoadAmberPrep ../InpFiles/$COMP.prepi
LoadAmberPrep ../InpFiles/$COMP2.prepi
LoadAmberPrep ../InpFiles/$COMP3.prepi
LoadAmberPrep ../InpFiles/$COMP4.prepi

LoadAmberPrep ../InpFiles/HEP.prepi
LoadAmberPrep ../InpFiles/ACE.prepi
LoadAmberPrep ../InpFiles/ETH.prepi
LoadAmberPrep ../InpFiles/ISO.prepi
LoadAmberPrep ../InpFiles/MCH.prepi
LoadAmberPrep ../InpFiles/TOL.prepi
LoadAmberPrep ../InpFiles/SO4.prepi


WAT = T4E

sys = loadpdb $SYSTEM.pdb


set sys box {67.0 67.0 200.0}

#setbox sys vdw
check sys

saveamberparm sys $SYSTEM.prmtop $SYSTEM.crd
savepdb sys $SYSTEM.tleap.pdb

quit
E2OF

cat << E4OF > min.in
initial minmiization prior to MD
&cntrl
 iwrap=1,
 imin=1,
 ntmin=1,
 dx0=0.01,
 ncyc=2000,
 maxcyc=4000,
 ntb=1,
 ntr=0,
 igb=0,
 cut=10,
/
E4OF

cat << E4OF > nvt.in
test nvt
  # Control Section
&cntrl
 ntx=1, nstlim=50000,
 ntc=2, ntf=2, cut=9.0,
 ntpr=10000, ntwr=10000, ntwx=10000, ntwe=10000,
 ntt=3, gamma_ln=10.0, temp0=100.0,
 dt=0.0005, 
 ntb=1, ntp=0,
 /
E4OF

cat << E4OF > nvt2.in
test nvt
  # Control Section
&cntrl
 ntx=1, nstlim=500000,
 ntc=2, ntf=2, cut=9.0,
 ntpr=20000, ntwr=100000, ntwx=20000, ntwe=20000,
 ntt=3, gamma_ln=10.0, temp0=300.0,
 dt=0.002, 
 ntb=1, ntp=0,
 /
E4OF
# ntb=2, ntp=1, taup=5.0, pres0=1.0, 

cat << E5OF > run_setup.qs
#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=4:nmlas=4
#PBS -l walltime=01:00:00
#PBS -A Project
#PBS -o /BEST4F/Saltwater/502W/$SYSTEM/Bash0.OUT
#PBS -e /BEST4F/Saltwater/502W/$SYSTEM/Bash0.ERR
#PBS -q debug
#PBS -N $SYSTEM
#PBS -V

module purge
module load gcc
module load nvidia
cd /BEST4F/Saltwater/502W/$SYSTEM/
source /programs/AMBER/ambertools25/amber.sh
source /programs/AMBER/pmemd24/amber.sh 
export LD_LIBRARY_PATH=/programs/AMBER/pmemd24/lib:$LD_LIBRARY_PATH

packmol < packmol.inp > packmol.log

tleap -s -f tleap.in > leap.log

echo "About to start MIN for $SYSTEM system"

#export CUDA_VISIBLE_DEVICES=1

pmemd.cuda_SPFP -O -i min.in -o min.out -p $SYSTEM.prmtop -c $SYSTEM.crd -r $SYSTEM.min.crd -ref $SYSTEM.crd -AllowSmallBox -x mdcrd.min.nc

pmemd.cuda_SPFP -O -i nvt.in -o nvt1.out -p $SYSTEM.prmtop -c $SYSTEM.min.crd -r $SYSTEM.nvt1.crd -ref $SYSTEM.crd -AllowSmallBox -x mdcrd.nvt1.nc

pmemd.cuda_SPFP -O -i nvt2.in -o nvt2.out -p $SYSTEM.prmtop -c $SYSTEM.nvt1.crd -r $SYSTEM.nvt2.crd -ref $SYSTEM.crd -AllowSmallBox -x mdcrd.nvt2.nc

E5OF
qsub run_setup.qs

echo "ran NVT on $SYSTEM for equilibration time of 1 ns"

cd ../

done
done
done
done
done
