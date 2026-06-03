import MDAnalysis as mda
from MDAnalysis.lib.distances import capped_distance
import numpy as np
import matplotlib.pyplot as plt
import os
import time
import pathlib
import numba
from multiprocessing import Pool, cpu_count
import argparse 

# =========================================================================
# --- JIT-COMPILED & PARALLEL FUNCTIONS (Optimized) ---
# =========================================================================

@numba.jit(nopython=True, fastmath=True)
def fast_kinetics_jit(contact_matrix):
    n_frames, n_pairs = contact_matrix.shape
    autocorr, continuous, count_autocorr = np.zeros(n_frames), np.zeros(n_frames), np.zeros(n_frames)
    
    for t in range(n_frames):
        view_t0 = contact_matrix[:-t] if t > 0 else contact_matrix
        view_t = contact_matrix[t:]
        autocorr[t] = np.sum(view_t0 & view_t)
        count_autocorr[t] = np.sum(view_t0)
        
    survival_state = contact_matrix.copy()
    continuous[0] = np.sum(survival_state[0])
    for t in range(1, n_frames):
        survival_state[t] = survival_state[t-1] & contact_matrix[t]
        continuous[t] = np.sum(survival_state[t])
        
    return autocorr, count_autocorr, continuous

def process_frame_chunk(args):
    """Processes a trajectory chunk for contact analysis."""
    (frame_start, frame_end, prmtop_path, traj_path, target_resname, 
     ion_info, wat_sel_indices, target_sel_indices, cutoffs, 
     target_map_info, multi_atom_ions, cosurf_info) = args
     
    u = mda.Universe(prmtop_path, traj_path)
    
    sel_wat_o = u.atoms[wat_sel_indices]
    sel_target = u.atoms[target_sel_indices]
    target_residues = u.select_atoms(f"resname {target_resname}").residues
    
    n_wat, n_target_res = len(sel_wat_o), target_map_info['n_target_res']
    target_atom_to_res_idx = target_map_info['map_array']
    n_frames_chunk = frame_end - frame_start
    
    # Recreate co-surfactant groups and mappings for atom-to-atom distances
    cosurfs = {}
    for name, info in cosurf_info.items():
        atoms = u.atoms[info['indices']]
        res_list = list(atoms.residues)
        r_map = {res.resindex: i for i, res in enumerate(res_list)}
        atom_to_res_idx = np.array([r_map.get(a.residue.resindex, -1) for a in atoms])
        cosurfs[name] = {'atoms': atoms, 'a2r_idx': atom_to_res_idx, 'n_res': len(res_list)}
    
    # Initialize chunk dictionaries
    chunk_data = {f'{target_resname}_WAT': np.zeros((n_frames_chunk, n_target_res, n_wat), dtype=bool)}
    
    for cosurf_name, cs in cosurfs.items():
        chunk_data[f'{target_resname}_{cosurf_name}'] = np.zeros((n_frames_chunk, n_target_res, cs['n_res']), dtype=bool)
        chunk_data[f'{cosurf_name}_WAT'] = np.zeros((n_frames_chunk, cs['n_res'], n_wat), dtype=bool)
    
    for name, info in ion_info.items():
        n_ion = info['count']
        chunk_data[f'{name}_{target_resname}'] = np.zeros((n_frames_chunk, n_ion, n_target_res), dtype=bool)
        chunk_data[f'{name}_WAT'] = np.zeros((n_frames_chunk, n_ion, n_wat), dtype=bool)
        for cosurf_name, cs in cosurfs.items():
            chunk_data[f'{name}_{cosurf_name}'] = np.zeros((n_frames_chunk, n_ion, cs['n_res']), dtype=bool)
            
    for i, ts in enumerate(u.trajectory[frame_start:frame_end]):
        target_com = target_residues.center_of_mass(compound='residues', unwrap=True)
        
        # Target-WAT
        pairs_target_wat = capped_distance(target_com, sel_wat_o.positions, max_cutoff=cutoffs['target_wat'], return_distances=False, box=u.dimensions)
        if len(pairs_target_wat) > 0:
            chunk_data[f'{target_resname}_WAT'][i, pairs_target_wat[:, 0], pairs_target_wat[:, 1]] = True
            
        # Co-Surfactants (REVERTED TO ATOM-TO-ATOM DISTANCE FOR ACCURACY)
        for cosurf_name, cs in cosurfs.items():
            # Target to CoSurf (Atom to Atom minimum)
            pairs_tc = capped_distance(sel_target.positions, cs['atoms'].positions, max_cutoff=cutoffs['cosurf'], return_distances=False, box=u.dimensions)
            if len(pairs_tc) > 0:
                t_res_idx = target_atom_to_res_idx[pairs_tc[:, 0]]
                cs_res_idx = cs['a2r_idx'][pairs_tc[:, 1]]
                chunk_data[f'{target_resname}_{cosurf_name}'][i, t_res_idx, cs_res_idx] = True
                
            # CoSurf to Water (COM to Atom)
            cs_com = cs['atoms'].residues.center_of_mass(compound='residues', unwrap=True)
            pairs_cw = capped_distance(cs_com, sel_wat_o.positions, max_cutoff=cutoffs['target_wat'], return_distances=False, box=u.dimensions)
            if len(pairs_cw) > 0:
                chunk_data[f'{cosurf_name}_WAT'][i, pairs_cw[:, 0], pairs_cw[:, 1]] = True
                
        # Ion interactions
        for ion_name, info in ion_info.items():
            resname = info['resname']
            c_off = cutoffs['anion'] if ion_name in ['Cl', 'SO4'] else cutoffs['cation']
            
            if ion_name in multi_atom_ions:
                ion_group = u.select_atoms(f"resname {resname}").residues
                if not ion_group: continue
                ion_pos = ion_group.center_of_mass(compound='residues', unwrap=True)
                
                pairs_ion_target = capped_distance(ion_pos, target_com, max_cutoff=c_off, return_distances=False, box=u.dimensions)
                if len(pairs_ion_target) > 0:
                    chunk_data[f'{ion_name}_{target_resname}'][i, pairs_ion_target[:, 0], pairs_ion_target[:, 1]] = True
            else:
                ion_group = u.select_atoms(f"resname {resname}")
                if len(ion_group) == 0: continue
                ion_pos = ion_group.positions
                
                pairs_ion_target = capped_distance(ion_pos, sel_target.positions, max_cutoff=c_off, return_distances=False, box=u.dimensions)
                if len(pairs_ion_target) > 0:
                    t_res_idx = target_atom_to_res_idx[pairs_ion_target[:, 1]]
                    chunk_data[f'{ion_name}_{target_resname}'][i, pairs_ion_target[:, 0], t_res_idx] = True
                    
            # Ion-WAT
            pairs_ion_wat = capped_distance(ion_pos, sel_wat_o.positions, max_cutoff=c_off, return_distances=False, box=u.dimensions)
            if len(pairs_ion_wat) > 0:
                chunk_data[f'{ion_name}_WAT'][i, pairs_ion_wat[:, 0], pairs_ion_wat[:, 1]] = True
                
            # Ion-CoSurfs
            for cosurf_name, cs in cosurfs.items():
                pairs_ion_cosurf = capped_distance(ion_pos, cs['atoms'].positions, max_cutoff=c_off, return_distances=False, box=u.dimensions)
                if len(pairs_ion_cosurf) > 0:
                    cs_res_idx = cs['a2r_idx'][pairs_ion_cosurf[:, 1]]
                    chunk_data[f'{ion_name}_{cosurf_name}'][i, pairs_ion_cosurf[:, 0], cs_res_idx] = True

    return chunk_data

# =========================================================================
# --- 3. MAIN SCRIPT LOGIC ---
# =========================================================================

def main(args):
    start_time = time.time()
    output_dir = pathlib.Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"Loading topology: {os.path.basename(args.prmtop)}")
    u = mda.Universe(args.prmtop, args.traj)
    n_frames = len(u.trajectory)
    print(f"Successfully loaded {n_frames} frames.")
    
    sel_wat_o = u.select_atoms("resname WAT and element O")
    sel_target = u.select_atoms(f"resname {args.target_resname}")
    
    if len(sel_target) == 0:
        print(f"Error: No atoms found for target '{args.target_resname}'."); return
        
    potential_ions = {"Mg": "MG", "Na": "Na+", "Ca": "CA", "Cl": "Cl-", "SO4": "SO4"}
    valid_ions = {name: {'resname': resname, 'count': len(u.select_atoms(f"resname {resname}").residues if name in args.multi_atom_ions else u.select_atoms(f"resname {resname}"))}
                  for name, resname in potential_ions.items() if len(u.select_atoms(f"resname {resname}")) > 0}
    
    valid_cosurfs = {}
    if args.co_surfactants:
        for c_name in args.co_surfactants:
            sel = u.select_atoms(f"resname {c_name}")
            if len(sel) > 0:
                valid_cosurfs[c_name] = {'indices': sel.indices, 'n_res': len(sel.residues)}
    
    target_res_list = list(sel_target.residues)
    res_index_map = {res.resindex: i for i, res in enumerate(target_res_list)}
    target_atom_to_res_idx = np.array([res_index_map.get(atom.residue.resindex, -1) for atom in sel_target])
    target_map_info = {'n_target_res': len(target_res_list), 'map_array': target_atom_to_res_idx}
    
    print("\nExtracting pair contacts in parallel...")
    n_cores = args.cores if args.cores else cpu_count()
    chunk_size = n_frames // n_cores
    frame_chunks = [(i * chunk_size, (i + 1) * chunk_size) for i in range(n_cores)]
    if n_frames % n_cores != 0: frame_chunks[-1] = (frame_chunks[-1][0], n_frames)
    
    cutoffs = {'cation': args.cutoff_cation, 'anion': args.cutoff_anion, 'target_wat': args.cutoff_target_wat, 'cosurf': args.cutoff_cosurf}
    arg_list = [(start, end, args.prmtop, args.traj, args.target_resname, valid_ions, sel_wat_o.indices, sel_target.indices, cutoffs, target_map_info, args.multi_atom_ions, valid_cosurfs) for start, end in frame_chunks]
    
    with Pool(processes=n_cores) as pool:
        results = pool.map(process_frame_chunk, arg_list)
    
    stitched_data = {}
    expected_keys = [f'{args.target_resname}_WAT']
    for cosurf in valid_cosurfs: 
        expected_keys.extend([f'{args.target_resname}_{cosurf}', f'{cosurf}_WAT'])
    for ion in valid_ions:
        expected_keys.extend([f"{ion}_{args.target_resname}", f"{ion}_WAT"])
        for cosurf in valid_cosurfs: expected_keys.append(f"{ion}_{cosurf}")
            
    for key in expected_keys:
        if key in results[0]:
            stitched_data[key] = np.vstack([res[key] for res in results]).reshape(n_frames, -1)
            
    print("\nRunning fast JIT kinetic math...")
    final_time_axis = np.arange(n_frames) * args.dt_ps
    kinetics_results = {}
    
    for name, matrix in stitched_data.items():
        ac_raw, count_ac, cont_raw = fast_kinetics_jit(matrix)
        
        # FIXED: Initialize fallback to ZEROS so it doesn't jump to 1.0 when contacts = 0
        autocorr = np.zeros(n_frames)
        continuous = np.zeros(n_frames)
        
        if count_ac[0] > 0:
            valid_a = count_ac > 0
            autocorr[valid_a] = ac_raw[valid_a] / count_ac[valid_a]
            if cont_raw[0] > 0: continuous = cont_raw / cont_raw[0]
            
        kinetics_results[name] = (autocorr, continuous)
        
        out_file = output_dir / f"{name}_kinetics.dat"
        np.savetxt(out_file, np.c_[final_time_axis, autocorr, continuous], header="Time(ps)  Autocorr_TCF  Continuous_Lifetime")

    print("\nGenerating cleaned structural plots...")
    colors = ['#e6194b', '#4363d8', '#3cb44b'] 
    
    # NEW STATISTICAL LIMIT: Only plot the first 60% of the trajectory to avoid tail-end noise
    max_plot_idx = int(n_frames * 0.60)
    plot_time_axis = final_time_axis[:max_plot_idx]
    
    if valid_ions:
        for ion_name in valid_ions.keys():
            plt.figure(figsize=(9, 6))
            plot_keys = [
                (f"{ion_name}_{args.target_resname}", f"{ion_name} to {args.target_resname}"),
                (f"{ion_name}_WAT", f"{ion_name} to Water"),
                (f"{args.target_resname}_WAT", f"{args.target_resname} to Water")
            ]
            for idx, (name, label) in enumerate(plot_keys):
                if name in kinetics_results:
                    autocorr = kinetics_results[name][0][:max_plot_idx]
                    plt.plot(plot_time_axis, autocorr, label=f"{label} Autocorr", linewidth=2.5, color=colors[idx])
                    
            plt.title(f"Hydration & Salt Binding: {ion_name} and {args.target_resname}", fontsize=14)
            plt.xlabel("Time (ps)", fontsize=12); plt.ylabel("Correlation Probability C(t)", fontsize=12)
            plt.xlim(0, plot_time_axis[-1]); plt.ylim(0, 1.05)
            plt.grid(True, linestyle=':', alpha=0.6); plt.legend(loc='upper right', fontsize='small')
            
            plot_file = output_dir / f"{args.target_resname}_{ion_name}_Basic_Trends.png"
            plt.savefig(plot_file, dpi=300, bbox_inches='tight'); plt.close()

    if valid_cosurfs:
        for cosurf_name in valid_cosurfs.keys():
            plt.figure(figsize=(9, 6))
            plot_keys = [
                (f"{args.target_resname}_{cosurf_name}", f"{args.target_resname} to {cosurf_name}"),
                (f"{args.target_resname}_WAT", f"{args.target_resname} to Water"),
                (f"{cosurf_name}_WAT", f"{cosurf_name} to Water")
            ]
            for idx, (name, label) in enumerate(plot_keys):
                if name in kinetics_results:
                    autocorr = kinetics_results[name][0][:max_plot_idx]
                    plt.plot(plot_time_axis, autocorr, label=f"{label} Autocorr", linewidth=2.5, color=colors[idx])

            plt.title(f"Co-Surfactant Hydration & Binding: {args.target_resname} and {cosurf_name}", fontsize=14)
            plt.xlabel("Time (ps)", fontsize=12); plt.ylabel("Correlation Probability C(t)", fontsize=12)
            plt.xlim(0, plot_time_axis[-1]); plt.ylim(0, 1.05)
            plt.grid(True, linestyle=':', alpha=0.6); plt.legend(loc='upper right', fontsize='small')
            
            plot_file = output_dir / f"{args.target_resname}_{cosurf_name}_CoSurf_Trends.png"
            plt.savefig(plot_file, dpi=300, bbox_inches='tight'); plt.close()
            
    print(f"\nAnalysis Complete! Finished in {time.time() - start_time:.2f} seconds.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Focused MD Analysis: Surfactant-Ion-CoSurfactant Lifetimes")
    parser.add_argument('-p', '--prmtop', type=str, required=True)
    parser.add_argument('-t', '--traj', type=str, required=True)
    parser.add_argument('-o', '--output_dir', type=str, required=True)
    parser.add_argument('-res', '--target_resname', type=str, default='CAP')
    parser.add_argument('-co', '--co_surfactants', nargs='+', default=['DEG', 'G8'])
    parser.add_argument('-cc', '--cutoff_cation', type=float, default=7.0)
    parser.add_argument('-ca', '--cutoff_anion', type=float, default=7.0)
    parser.add_argument('-ctw', '--cutoff_target_wat', type=float, default=7.0)
    parser.add_argument('-cco', '--cutoff_cosurf', type=float, default=7.0)
    parser.add_argument('-dt', '--dt_ps', type=float, required=True)
    parser.add_argument('-m', '--multi_atom_ions', nargs='+', default=['SO4'])
    parser.add_argument('-c', '--cores', type=int, default=None)
    
    args = parser.parse_args()
    main(args)
