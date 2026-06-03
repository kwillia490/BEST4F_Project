import os
import pathlib
import pandas as pd
from collections import defaultdict

# =============================================================================
# --- CONFIGURATION AND CONTROL VARIABLES ---
# =============================================================================

# 1. Main Directory
# Set the path to the main directory containing all your simulation folders.
MAIN_DIRECTORY = r'\BEST4F\Task_SALT\Water'

# 2. Analysis Mode Toggle
# Change this to "HB" for Hydrogen Bonding or "LIE" for Linear Interaction Energy
ANALYSIS_MODE = "LIE" 

# 3. Mode-Specific Configurations
if ANALYSIS_MODE == "HB":
    TARGET_DAT_FILE = "hbdats.dat"
    OUTPUT_FILENAME = "HB_summary_calculated.csv"
    HEADER_COL_IDX = 7  # 0-based index for the column containing variable names
    VALUE_COL_IDX = 1   # 0-based index for the column containing the numerical values
    
elif ANALYSIS_MODE == "LIE":
    TARGET_DAT_FILE = "liedats_final.dat"
    OUTPUT_FILENAME = "LIE_summary_advanced_calculations_052226.csv"
    HEADER_COL_IDX = 7  # 0-based index for the column containing variable names
    VALUE_COL_IDX = 1   # 0-based index for the column containing the numerical values

# =============================================================================
# --- DATA PREPROCESSING LOGIC ---
# =============================================================================

def process_dat_file(dat_path: pathlib.Path, header_col: int, value_col: int, mode: str) -> dict:
    """
    Reads a .dat file, extracts headers and values based on column indices,
    and performs necessary mathematical aggregations depending on the mode.
    """
    raw_data_map = {}
    
    try:
        with open(dat_path, 'r') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines or comments
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split()
                
                # Ensure columns exist before trying to access them
                if header_col < len(parts) and value_col < len(parts):
                    # Clean up any potential quotation marks around headers
                    header_title = parts[header_col].strip('"')
                    
                    # Convert values to numeric, coercing invalid data into NaNs
                    row_value = pd.to_numeric(parts[value_col], errors='coerce')
                    raw_data_map[header_title] = row_value

        # --- Data Transformation & Calculation ---
        if mode == "LIE":
            summed_energies = {}
            # Find all EELEC columns from our extracted keys
            e_elec_cols = [col for col in raw_data_map.keys() if col.endswith('[EELEC]')]
            
            if not e_elec_cols:
                print(f"  -> [WARNING] No '[EELEC]' columns found in '{dat_path.name}'.")
                return {}
                
            # Step 1: Calculate the sum of EELEC+EVDW for all pairs
            for eelec_col in e_elec_cols:
                base_name = eelec_col.replace('[EELEC]', '')
                evdw_col = f'{base_name}[EVDW]'
                
                # Verify that the corresponding EVDW column exists
                if evdw_col in raw_data_map:
                    e_elec_val = raw_data_map[eelec_col]
                    e_vdw_val = raw_data_map[evdw_col]
                    
                    # Ensure neither value is missing (NaN) before summing
                    if pd.notna(e_elec_val) and pd.notna(e_vdw_val):
                        summed_energies[base_name] = e_elec_val + e_vdw_val
                    else:
                        print(f"  -> [WARNING] Missing numeric data for '{base_name}' in '{dat_path.name}'.")
            
            # Step 2: Perform the advanced calculations
            results = {}
            
            # Calculations for SurfSolv A-D and FuelWat A-D
            for surf_id in ['A', 'B', 'C', 'D']:
                s_s_key = f'Surf{surf_id}-Surf'
                s_f_key = f'Surf{surf_id}-Fuel'
                s_w_key = f'Surf{surf_id}-Wat'
                
                # Check if all required components exist for this Surf ID
                if all(k in summed_energies for k in [s_s_key, s_f_key, s_w_key]):
                    s_s = summed_energies[s_s_key]
                    s_f = summed_energies[s_f_key]
                    s_w = summed_energies[s_w_key]
                    
                    # SurfSolv calculation
                    denominator_ss = s_f + s_w
                    results[f'SurfSolv_{surf_id}'] = s_s / denominator_ss if denominator_ss != 0 else 0
                    
                    # FuelWat calculation
                    results[f'FuelWat_{surf_id}'] = s_f / s_w if s_w != 0 else 0

            # Aggregate calculations
            surf_surf_vals = [v for k, v in summed_energies.items() if 'Surf' in k and '-Surf' in k]
            surf_fuel_vals = [v for k, v in summed_energies.items() if 'Surf' in k and '-Fuel' in k]
            surf_wat_vals = [v for k, v in summed_energies.items() if 'Surf' in k and '-Wat' in k]
            
            # Surfs-LIE calculation
            surfs_lie = sum(surf_surf_vals)
            results['Surfs-LIE'] = surfs_lie
            
            # fuelwat_of_surfactants and surfsolv calculations
            sum_s_f = sum(surf_fuel_vals)
            sum_s_w = sum(surf_wat_vals)
            
            denominator_fos = sum_s_w
            results['fuelwat_of_surfactants'] = sum_s_f / denominator_fos if denominator_fos != 0 else 0
            
            denominator_ssolv = sum_s_f + sum_s_w
            results['surfsolv'] = surfs_lie / denominator_ssolv if denominator_ssolv != 0 else 0
            
            # AVG_1-12 calculation
            name_vals = []
            for i in range(14, 26): # name14 to name25
                name_key = f'name{i}'
                if name_key in summed_energies:
                    name_vals.append(summed_energies[name_key])
            
            results['AVG_1-12'] = sum(name_vals) / len(name_vals) if name_vals else 0
            
            # Merge both the base summed energies and the advanced calculation results
            summed_energies.update(results)
            return summed_energies
            
        elif mode == "HB":
            # For Hydrogen Bonding, simply return the raw parsed values without summing
            return raw_data_map

    except Exception as e:
        print(f"  -> [ERROR] Failed to process {dat_path}: {e}")
        return {}

def main():
    print(f"--- STARTING {ANALYSIS_MODE} WORKFLOW ---")
    
    main_dir = pathlib.Path(MAIN_DIRECTORY)
    if not main_dir.is_dir():
        print(f"\n[!] Error: The specified main directory does not exist: '{MAIN_DIRECTORY}'")
        return
        
    # Search for all target .dat files across sub-directories
    search_pattern = f'**/Analysis/Cpptraj*/{TARGET_DAT_FILE}'
    dat_files = list(main_dir.glob(search_pattern))
    
    if not dat_files:
        print(f"\n[!] No '{TARGET_DAT_FILE}' files were found with the specified path structure.")
        return
        
    print(f"Found {len(dat_files)} files to process. Extracting data...\n")
    all_results = {}
    
    # Process each found .dat file
    for file_path in dat_files:
        try:
            # Dynamically grab the sub-directory variable name relative to the 'Analysis' folder
            variable_name = file_path.parts[file_path.parts.index('Analysis') - 1]
            print(f"Processing: {variable_name}")
            
            extracted_data = process_dat_file(file_path, HEADER_COL_IDX, VALUE_COL_IDX, ANALYSIS_MODE)
            
            if extracted_data:
                all_results[variable_name] = extracted_data
                
        except (ValueError, IndexError):
            print(f"  -> [WARNING] Could not determine 'variable_name' from path: {file_path}")
            
    if not all_results:
        print("\n[!] Processing complete, but no valid data was successfully extracted.")
        return
        
    # --- Convert to DataFrame and Export ---
    final_df = pd.DataFrame.from_dict(all_results, orient='index')
    final_df.index.name = 'variable_name'
    
    output_path = main_dir / OUTPUT_FILENAME
    final_df.to_csv(output_path)
    
    print("-" * 50)
    print("Processing complete!")
    print(f"Summary saved to: '{output_path}'")
    print("\nFinal Data Preview:")
    print(final_df.head())

if __name__ == '__main__':
    main()
