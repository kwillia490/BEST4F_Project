#!/bin/csh
#gen_pbs version: 2.3.0
#PBS -A           Project
#PBS -N           CB_m062x_6-311g
#PBS -joe
#PBS -e           gsubmit.oe
#PBS -o           gsubmit.oe
#PBS -M           email
#PBS -mbe
#PBS -l           walltime=24:00:00
#PBS -l           select=1:ncpus=192:mpiprocs=192
#PBS -q           standard
#PBS -l           application=gaussian

### Go to the correct directory
cd "$PBS_O_WORKDIR"

### Copy original input file because the executable
### below will edit it. This keeps it FRESH.
#cp Water.gjf input.com
set INPUT="CB_6311g.gjf"
set OUTPUT="CB_6311g.log"

### What am I running? g16!!
set EXEC = g16

### Set up scratch dir named by $PBS_JOBID
setenv GAUSS_SCRDIR $WORKDIR/tmp/$PBS_JOBID
if !(-e $GAUSS_SCRDIR) then
 mkdir $GAUSS_SCRDIR
endif

echo "Job $PBS_JOBID started on `date` ">JOB_${PBS_JOBID}_run.log

$EXEC $INPUT $OUTPUT SMP

echo "Job ended on `date`">>JOB_${PBS_JOBID}_run.log
