#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=1   
#PBS -l walltime=11:45:00
#PBS -A ERDCV00898FAE
#PBS -o /BEST4F/Saltwater/502W/Analysis/Bash_GRID_VIS_Total.OUT
#PBS -e /BEST4F/Saltwater/502W/Analysis/Bash_GRID_VIS_Total.ERR
#PBS -q standard
#PBS -N cpptraj
#PBS -V

module purge
module load gcc/12.2.1
module load nvidia/cuda/cuda-12.4
module load openmpi/5.0.7

cd /BEST4F/Saltwater/502W/Analysis

source /AMBER/pmemd24/amber.sh 
source /amber24_src/AmberTools/src/cpptraj/cpptraj.sh
export LD_LIBRARY_PATH=/nvidia/lib64:$LD_LIBRARY_PATH
export LD_LIBRARY_PATH=/AMBER/pmemd24/lib:$LD_LIBRARY_PATH

for NAME1 in 11n; do 
for NAME2 in G8; do
for NAME3 in DEG; do
for NAME4 in CHT; do
for COMP in tEn; do 
for COMP2 in G8; do
for COMP3 in DEG; do
for COMP4 in CHT; do
for FUEL in GAS; do 
for TEST in Saltwater; do

SYSTEM=$NAME1.$NAME2.$NAME3.$FUEL.$TEST

#cd $SYSTEM
#mkdir -p Cpptraj.$SYSTEM.NVT.11
cd Cpptraj.$SYSTEM.NVT.11

# =======================================================================
# DEFINE YOUR MOLECULE RANGE HERE
# =======================================================================
START_CAP=1
END_CAP=6

# =======================================================================
# STEP 1A: Generate FULL system reference frame (From Equilibrated Frame 1000)
# =======================================================================
cat << EOF > Make_Ref.in
parm ../../StartCrds/$SYSTEM.prmtop

# ONLY load the last frame (frame 1000)
trajin ../../$SYSTEM/NVT.11/mdcrd.nc 1000 1000

# Center and image on CAP 1
center :1 mass origin
image origin center familiar

# Save the FULL system to use as the mathematical reference
trajout centered_ref.rst7 restart
run
EOF
cpptraj < Make_Ref.in > Make_Ref.out

# =======================================================================
# STEP 1B: Generate CLEAN visual PDB for ChimeraX (From Equilibrated Frame 1000)
# =======================================================================
cat << EOF > Make_PDB.in
parm ../../StartCrds/$SYSTEM.prmtop
trajin ../../$SYSTEM/NVT.11/mdcrd.nc 1000 1000

center :1 mass origin
image origin center familiar

# Explicitly strip away everything that is NOT residue 1
strip !(:1)

# Save the perfect 54-atom PDB for your visual anchor
trajout perfect_anchor.pdb pdb
run
EOF
cpptraj < Make_PDB.in > Make_PDB.out

# =======================================================================
# STEP 2: Loop through every CAP and generate perfectly aligned grids
# =======================================================================
for ANCHOR in $(seq $START_CAP $END_CAP); do

    cat << EOF > GRID_VIS_Anchor_${ANCHOR}.in
    parm ../../StartCrds/$SYSTEM.prmtop
    # Stream the full trajectory for the actual grid calculation
    trajin ../../$SYSTEM/NVT.11/mdcrd.nc 1 1000 1

    # Load the FULL raw trajectory frame 1000 as the reference
    reference centered_ref.rst7 [ref_frame]

    # Center and image the trajectory on the CURRENT anchor
    center :$ANCHOR mass origin
    image origin center familiar

    # ANGULAR LOCK: Force the current anchor to align to the orientation of CAP #1 
    # The 'notranslate' keeps it safely at the (0,0,0) origin.
    rms :$ANCHOR ref [ref_frame] :1 notranslate

    # Calculate Grids built around the (0,0,0) origin
    grid grid_wat_${ANCHOR}.dx 100 0.5 100 0.5 100 0.5 :WAT@O center :$ANCHOR
    
    # --- ADDED: All Salt Ion Grids ---
    # Coarser 1.0 spacing used to capture rare ions effectively
    grid grid_Mg_${ANCHOR}.dx 50 1.0 50 1.0 50 1.0 :MG center :$ANCHOR
    grid grid_Na_${ANCHOR}.dx 50 1.0 50 1.0 50 1.0 :Na+ center :$ANCHOR
    grid grid_Ca_${ANCHOR}.dx 50 1.0 50 1.0 50 1.0 :CA center :$ANCHOR
    grid grid_Cl_${ANCHOR}.dx 50 1.0 50 1.0 50 1.0 :Cl- center :$ANCHOR
    grid grid_SO4_${ANCHOR}.dx 50 1.0 50 1.0 50 1.0 :SO4 center :$ANCHOR

    # --- Surfactant Grids ---
    grid grid_DEG_${ANCHOR}.dx 100 0.5 100 0.5 100 0.5 :$COMP3 center :$ANCHOR
    grid grid_G8_${ANCHOR}.dx 100 0.5 100 0.5 100 0.5 :$COMP2 center :$ANCHOR
    
    # Other CAPs (All CAPs EXCEPT the current anchor)
    grid grid_other_11ns_${ANCHOR}.dx 100 0.5 100 0.5 100 0.5 '(:$COMP)&(!:$ANCHOR)' center :$ANCHOR

    run
EOF

    # Run cpptraj for this specific anchor
    echo "Running grid calculation for CAP $ANCHOR..."
    cpptraj < GRID_VIS_Anchor_${ANCHOR}.in > GRID_VIS_Anchor_${ANCHOR}.out

done

echo "Finished running system $SYSTEM"

# FIXED: Replaced 'cd ../' with 'cd ../../' to properly return to Analysis directory
cd ../../

done
done
done
done
done
done
done
done
done
done

wait
echo "Done running all systems"

