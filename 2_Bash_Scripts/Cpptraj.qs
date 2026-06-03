#!/bin/bash
#PBS -l select=1:ncpus=92:mpiprocs=1   
#PBS -l walltime=11:45:00
#PBS -A Project
#PBS -o /BEST4F/502W/Analysis/Bash1Cpptraj.OUT
#PBS -e /BEST4F/502W/Analysis/Bash1Cpptraj.ERR
#PBS -q standard
#PBS -N cpptraj
#PBS -V

module purge
module load gcc
module load nvidia
module load openmpi
cd /BEST4F/502W/Analysis
source /AMBER/pmemd24/amber.sh 
source /amber24_src/AmberTools/src/cpptraj/cpptraj.sh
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

for TEST in R1; do

SYSTEM=$NAME1.$NAME2.$NAME3.$FUEL.$TEST

cd $SYSTEM

#rm -rf Cpptraj.$SYSTEM.NVT.11
mkdir Cpptraj.$SYSTEM.NVT.11
cd Cpptraj.$SYSTEM.NVT.11

cat << E4OF > cpptraj.in
parm ../../StartCrds/$SYSTEM.prmtop
trajin ../../$SYSTEM/NVT.11/mdcrd.nc 1 1000 1

autoimage :7000
autoimage :WAT ##!:$COMP,$COMP2,$COMP3,$COMP4,WAT

density out $SYSTEM.Density.dat delta 0.5 ":$COMP" ":$COMP2" ":$COMP3" ":$COMP4" ":WAT" "!:$COMP,$COMP2,$COMP3,$COMP4,WAT" ":$COMP,$COMP2,$COMP3,$COMP4"

density out $SYSTEM.Partial.Charge.Density.dat delta 2.0 charge ":$COMP" ":$COMP2" ":$COMP3" ":WAT" "!:$COMP,$COMP2,$COMP3,WAT" ":$COMP,$COMP2,$COMP3" ":Na+" ":Cl-" ":SO4" ":CA" ":MG" ":Na+,Cl-" ":MG,Cl-" ":Na+,SO4" ":CA,Cl-" ":Na+,Cl-,SO4,CA,MG"

hbond $SYSTEM.Form.HB1 out $SYSTEM.Form.HB1.$COMP.nhb.dat :$COMP avgout $SYSTEM.Form.HB1.$COMP.solute_avg.dat nointramol solventdonor :WAT@H1,H2 solventacceptor :WAT@O solvout $SYSTEM.Form.HB1.$COMP.solvhb.dat

hbond $SYSTEM.Form.HB2 out $SYSTEM.Form.HB2.$COMP2.nhb.dat :$COMP2 avgout $SYSTEM.Form.HB2.$COMP2.solute_avg.dat nointramol solventdonor :WAT@H1,H2 solventacceptor :WAT@O solvout $SYSTEM.Form.HB2.$COMP2.solvhb.dat

hbond $SYSTEM.Form.HB3 out $SYSTEM.Form.HB3.$COMP3.nhb.dat :$COMP3 avgout $SYSTEM.Form.HB3.$COMP3.solute_avg.dat nointramol solventdonor :WAT@H1,H2 solventacceptor :WAT@O solvout $SYSTEM.Form.HB3.$COMP3.solvhb.dat

hbond $SYSTEM.Form.HB4 out $SYSTEM.Form.HB4.$COMP4.nhb.dat :$COMP4 avgout $SYSTEM.Form.HB4.$COMP4.solute_avg.dat nointramol solventdonor :WAT@H1,H2 solventacceptor :WAT@O solvout $SYSTEM.Form.HB4.$COMP4.solvhb.dat

hbond $SYSTEM.Form.HBall out $SYSTEM.Form.HBall$COMP.nhb.dat :$COMP,$COMP2,$COMP3,$COMP4 avgout $SYSTEM.Form.HBall.$COMP.solute_avg.dat nointramol solventdonor :WAT@H1,H2 solventacceptor :WAT@O solvout $SYSTEM.Form.HBall.both.solvhb.dat


lie SurfA-Wat :$COMP :WAT
lie SurfA-Fuel :$COMP !:$COMP,$COMP2,$COMP3,$COMP4,WAT
lie SurfA-Surf :$COMP :$COMP2,$COMP3,$COMP4
lie SurfB-Surf :$COMP2 :$COMP,$COMP3,$COMP4
lie SurfC-Surf :$COMP3 :$COMP,$COMP2,$COMP4
lie SurfD-Surf :$COMP4 :$COMP,$COMP2,$COMP3
lie SurfB-Wat :$COMP2 :WAT
lie SurfB-Fuel :$COMP2 !:$COMP,$COMP2,$COMP3,$COMP4,WAT
lie SurfC-Wat :$COMP3 :WAT
lie SurfC-Fuel :$COMP3 !:$COMP,$COMP2,$COMP3,$COMP4,WAT
lie SurfD-Wat :$COMP4 :WAT
lie SurfD-Fuel :$COMP4 !:$COMP,$COMP2,$COMP3,$COMP4,WAT
lie Wat-Fuel :WAT !:$COMP,COMP2,$COMP3,$COMP4,WAT

lie name14 :1 :$COMP,$COMP2,$COMP3,$COMP4&!:1
lie name15 :2 :$COMP,$COMP2,$COMP3,$COMP4&!:2
lie name16 :3 :$COMP,$COMP2,$COMP3,$COMP4&!:3
lie name17 :4 :$COMP,$COMP2,$COMP3,$COMP4&!:4
lie name18 :5 :$COMP,$COMP2,$COMP3,$COMP4&!:5
lie name19 :6 :$COMP,$COMP2,$COMP3,$COMP4&!:6
lie name20 :7 :$COMP,$COMP2,$COMP3,$COMP4&!:7
lie name21 :8 :$COMP,$COMP2,$COMP3,$COMP4&!:8
lie name22 :9 :$COMP,$COMP2,$COMP3,$COMP4&!:9
lie name23 :10 :$COMP,$COMP2,$COMP3,$COMP4&!:10
lie name24 :11 :$COMP,$COMP2,$COMP3,$COMP4&!:11
lie name25 :12 :$COMP,$COMP2,$COMP3,$COMP4&!:12

avg SurfA-Wat[EVDW] SurfA-Fuel[EVDW] SurfA-Surf[EVDW] SurfB-Surf[EVDW] SurfC-Surf[EVDW] SurfD-Surf[EVDW] SurfB-Wat[EVDW] SurfB-Fuel[EVDW] SurfC-Wat[EVDW] SurfC-Fuel[EVDW] SurfD-Wat[EVDW] SurfD-Fuel[EVDW] Wat-Fuel[EVDW] name14[EVDW] name15[EVDW] name16[EVDW] name17[EVDW] name18[EVDW] name19[EVDW] name20[EVDW] name21[EVDW] name22[EVDW] name23[EVDW] name24[EVDW] name25[EVDW] SurfA-Wat[EELEC] SurfA-Fuel[EELEC] SurfA-Surf[EELEC] SurfB-Surf[EELEC] SurfC-Surf[EELEC] SurfD-Surf[EELEC] SurfB-Wat[EELEC] SurfB-Fuel[EELEC] SurfC-Wat[EELEC] SurfC-Fuel[EELEC] SurfD-Wat[EELEC] SurfD-Fuel[EELEC] Wat-Fuel[EELEC] name14[EELEC] name15[EELEC] name16[EELEC] name17[EELEC] name18[EELEC] name19[EELEC] name20[EELEC] name21[EELEC] name22[EELEC] name23[EELEC] name24[EELEC] name25[EELEC] out liedats_final.dat
 
avg $SYSTEM.Form.HB1[UV] $SYSTEM.Form.HB2[UV] $SYSTEM.Form.HB3[UV] $SYSTEM.Form.HB4[UV] $SYSTEM.Form.HBall[UV] $SYSTEM.Form.HB1[UU] $SYSTEM.Form.HB2[UU] $SYSTEM.Form.HB3[UU] $SYSTEM.Form.HB4[UU] $SYSTEM.Form.HBall[UU] $SYSTEM.Form.HB1[Bridge] $SYSTEM.Form.HB2[Bridge] $SYSTEM.Form.HB3[Bridge] $SYSTEM.Form.HB4[Bridge] $SYSTEM.Form.HBall[Bridge] out hbdats.dat

radial out $SYSTEM.rdf.Na.dat 0.5 15 :$COMP,$COMP2,$COMP3 :Na+ volume bymol1 bymol2
radial out $SYSTEM.rdf.Cl.dat 0.5 15 :$COMP,$COMP2,$COMP3 :Cl- volume bymol1 bymol2
radial out $SYSTEM.rdf.SO4.dat 0.5 15 :$COMP,$COMP2,$COMP3 :SO4 volume bymol1 bymol2
radial out $SYSTEM.rdf.Ca.dat 0.5 15 :$COMP,$COMP2,$COMP3 :CA volume bymol1 bymol2
radial out $SYSTEM.rdf.Mg.dat 0.5 15 :$COMP,$COMP2,$COMP3 :MG volume bymol1 bymol2
radial out $SYSTEM.rdf.Salt.dat 0.5 15 :$COMP,$COMP2,$COMP3 :Na+,Cl-,SO4,CA,MG volume bymol1 bymol2
radial out $SYSTEM.rdf.Water.dat 0.5 15 :$COMP,$COMP2,$COMP3 :WAT volume bymol1 bymol2
radial out $SYSTEM.rdfbyatom.Salt.dat 0.5 15 :$COMP,$COMP2,$COMP3 :Na+,Cl-,SO4,CA,MG volume nointramol

radial out $COMP.rdf.Na.dat 0.5 15 :$COMP :Na+ volume bymol1 bymol2
radial out $COMP.rdf.Cl.dat 0.5 15 :$COMP :Cl- volume bymol1 bymol2
radial out $COMP.rdf.SO4.dat 0.5 15 :$COMP :SO4 volume bymol1 bymol2
radial out $COMP.rdf.Ca.dat 0.5 15 :$COMP :CA volume bymol1 bymol2
radial out $COMP.rdf.Mg.dat 0.5 15 :$COMP :MG volume bymol1 bymol2
radial out $COMP.rdf.Salt.dat 0.5 15 :$COMP :Na+,Cl-,SO4,CA,MG volume bymol1 bymol2
radial out $COMP.rdf.Water.dat 0.5 15 :$COMP :WAT volume bymol1 bymol2
radial out $COMP.rdf.$COMP2.dat 0.5 15 :$COMP2 :WAT volume bymol1 bymol2
radial out $COMP.rdf.$COMP3.dat 0.5 15 :$COMP3 :WAT volume bymol1 bymol2
radial out $COMP.rdfbyatom.Salt.dat 0.5 15 :$COMP :Na+,Cl-,SO4,CA,MG volume nointramol

radial out $COMP2.rdf.Na.dat 0.5 15 :$COMP2 :Na+ volume bymol1 bymol2
radial out $COMP2.rdf.Cl.dat 0.5 15 :$COMP2 :Cl- volume bymol1 bymol2
radial out $COMP2.rdf.SO4.dat 0.5 15 :$COMP2 :SO4 volume bymol1 bymol2
radial out $COMP2.rdf.Ca.dat 0.5 15 :$COMP2 :CA volume bymol1 bymol2
radial out $COMP2.rdf.Mg.dat 0.5 15 :$COMP2 :MG volume bymol1 bymol2
radial out $COMP2.rdf.Salt.dat 0.5 15 :$COMP2 :Na+,Cl-,SO4,CA,MG volume bymol1 bymol2
radial out $COMP2.rdf.Water.dat 0.5 15 :$COMP2 :WAT volume bymol1 bymol2
radial out $COMP2.rdfbyatom.Salt.dat 0.5 15 :$COMP2 :Na+,Cl-,SO4,CA,MG volume nointramol

radial out $COMP3.rdf.Na.dat 0.5 15 :$COMP3 :Na+ volume bymol1 bymol2
radial out $COMP3.rdf.Cl.dat 0.5 15 :$COMP3 :Cl- volume bymol1 bymol2
radial out $COMP3.rdf.SO4.dat 0.5 15 :$COMP3 :SO4 volume bymol1 bymol2
radial out $COMP3.rdf.Ca.dat 0.5 15 :$COMP3 :CA volume bymol1 bymol2
radial out $COMP3.rdf.Mg.dat 0.5 15 :$COMP3 :MG volume bymol1 bymol2
radial out $COMP3.rdf.Salt.dat 0.5 15 :$COMP3 :Na+,Cl-,SO4,CA,MG volume bymol1 bymol2
radial out $COMP3.rdf.Water.dat 0.5 15 :$COMP3 :WAT volume bymol1 bymol2
radial out $COMP3.rdfbyatom.Salt.dat 0.5 15 :$COMP3 :Na+,Cl-,SO4,CA,MG volume nointramol

radial out Na.rdf.Water.dat 0.5 15 :Na+ :WAT volume bymol1 bymol2
radial out Cl.rdf.Water.dat 0.5 15 :Cl- :WAT volume bymol1 bymol2
radial out MG.rdf.Water.dat 0.5 15 :MG :WAT volume bymol1 bymol2
radial out CA.rdf.Water.dat 0.5 15 :CA :WAT volume bymol1 bymol2
radial out SO4.rdf.Water.dat 0.5 15 :SO4 :WAT volume bymol1 bymol2

E4OF

cpptraj < cpptraj.in > cpptraj.out &

echo "Started running system $SYSTEM"

cd ../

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
