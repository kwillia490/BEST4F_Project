import os
import pathlib
import pandas as pd
from collections import defaultdict

# =============================================================================
# --- CONFIGURATION AND CONTROL VARIABLES ---
# =============================================================================

# 1. Main Directory
# Set the path to the main directory containing all your simulation folders.
MAIN_DIRECTORY = r'\BEST4F\Task_SALT\Saltwater'

# 2. File Settings
TARGET_DAT_FILE = "hbdats.dat"
OUTPUT_FILENAME = "HB_summary_calculated_052226.csv"

# 3. Data Extraction Settings
HEADER_COL_IDX = 7  # 0-based index for the column containing variable names
VALUE_COL_IDX = 1   # 0-based index for the column containing the numerical values

# =============================================================================
# --- DATA PREPROCESSING LOGIC ---
# =============================================================================

def process_hb_dat_file(dat_path: pathlib.Path, header_col: int, value_col: int) -> dict:
    """
    Reads a .dat file, extracts headers and values, and performs 
    advanced Hydrogen Bonding (HB) calculations including [UV] logic.
    """
    raw_data_map = {}
    
    try:
        # --- Parse the raw .dat file ---
        with open(dat_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split()
                if header_col < len(parts) and value_col < len(parts):
                    header_title = parts[header_col].strip('"')
                    row_value = pd.to_numeric(parts[value_col], errors='coerce')
                    raw_data_map[header_title] = row_value

        # --- Categorize columns by HB type ---
        hb_bases = {
            'HB1': [col for col in raw_data_map if '.HB1[' in col or col.startswith('HB1[')],
            'HB2': [col for col in raw_data_map if '.HB2[' in col or col.startswith('HB2[')],
            'HB3': [col for col in raw_data_map if '.HB3[' in col or col.startswith('HB3[')],
            'HB4': [col for col in raw_data_map if '.HB4[' in col or col.startswith('HB4[')],
            'HBall': [col for col in raw_data_map if '.HBall[' in col or col.startswith('HBall[')]
        }
        
        results = {}
        
        # --- Calculation 1: Individual Totals (HB1 - HB4) ---
        hb_idivid_tot = 0.0
        
        for i in range(1, 5): 
            key = f'HB{i}'
            uu_col = next((col for col in hb_bases[key] if col.endswith('[UU]')), None)
            bridge_col = next((col for col in hb_bases[key] if col.endswith('[Bridge]')), None)
            uv_col = next((col for col in hb_bases[key] if col.endswith('[UV]')), None)
            
            # Extract values if columns exist
            hb_uu = raw_data_map.get(uu_col) if uu_col else pd.NA
            hb_bridge = raw_data_map.get(bridge_col) if bridge_col else pd.NA
            hb_uv = raw_data_map.get(uv_col) if uv_col else pd.NA
            
            # Store raw extracted values
            results[f'HB{i}[UU]'] = hb_uu
            results[f'HB{i}[Bridge]'] = hb_bridge
            results[f'HB{i}[UV]'] = hb_uv
            
            # Calculate Individual Total (Incorporating UV)
            if pd.notna(hb_uu) and pd.notna(hb_bridge) and pd.notna(hb_uv):
                individual_total = ((2 * hb_uu) + hb_bridge + (2 * hb_uv)) / 2
                results[f'HB{i}_Tot'] = individual_total
                hb_idivid_tot += individual_total
                
            # Fallback calculation if UV doesn't exist for this specific pair but UU and Bridge do
            elif pd.notna(hb_uu) and pd.notna(hb_bridge):
                individual_total = ((2 * hb_uu) + hb_bridge) / 2
                results[f'HB{i}_Tot'] = individual_total
                hb_idivid_tot += individual_total

        results['HB_idividTot'] = hb_idivid_tot

        # --- Calculation 2: HBall_Tot ---
        hball_tot = 0.0
        uu_col_all = next((col for col in hb_bases['HBall'] if col.endswith('[UU]')), None)
        bridge_col_all = next((col for col in hb_bases['HBall'] if col.endswith('[Bridge]')), None)
        uv_col_all = next((col for col in hb_bases['HBall'] if col.endswith('[UV]')), None)
        
        if uu_col_all and bridge_col_all and uv_col_all:
            hball_uu = raw_data_map.get(uu_col_all)
            hball_bridge = raw_data_map.get(bridge_col_all)
            hball_uv = raw_data_map.get(uv_col_all)
            
            results['HBall[UU]'] = hball_uu
            results['HBall[Bridge]'] = hball_bridge
            results['HBall[UV]'] = hball_uv
            
            if pd.notna(hball_uu) and pd.notna(hball_bridge) and pd.notna(hball_uv):
                hball_tot = (2 * hball_uu) + hball_bridge + (2 * hball_uv)
                
        results['HBall_Tot'] = hball_tot
        
        return results

    except Exception as e:
        print(f"  -> [ERROR] Failed to process {dat_path}: {e}")
        return {}


def main():
    print("--- STARTING ADVANCED HB WORKFLOW ---")
    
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
        
    print(f"Found {len(dat_files)} files to process. Extracting and calculating data...\n")
    all_results = {}
    
    # Process each found .dat file
    for file_path in dat_files:
        try:
            variable_name = file_path.parts[file_path.parts.index('Analysis') - 1]
            print(f"Processing: {variable_name}")
            
            calculated_data = process_hb_dat_file(file_path, HEADER_COL_IDX, VALUE_COL_IDX)
            
            if calculated_data:
                all_results[variable_name] = calculated_data
                
        except (ValueError, IndexError):
            print(f"  -> [WARNING] Could not determine 'variable_name' from path: {file_path}")
            
    if not all_results:
        print("\n[!] Processing complete, but no valid data was successfully extracted.")
        return
        
    # --- Convert to DataFrame and Export ---
    final_df = pd.DataFrame.from_dict(all_results, orient='index')
    final_df.index.name = 'variable_name'
    
    # Set the strict column order requested
    column_order = [
        'HB1[UU]', 'HB1[Bridge]', 'HB1[UV]', 'HB1_Tot',
        'HB2[UU]', 'HB2[Bridge]', 'HB2[UV]', 'HB2_Tot',
        'HB3[UU]', 'HB3[Bridge]', 'HB3[UV]', 'HB3_Tot',
        'HB4[UU]', 'HB4[Bridge]', 'HB4[UV]', 'HB4_Tot',
        'HBall[UU]', 'HBall[Bridge]', 'HBall[UV]',
        'HB_idividTot', 'HBall_Tot'
    ]
    
    # Filter to ensure we only include columns that actually exist in our dataset
    existing_cols = [col for col in column_order if col in final_df.columns]
    final_df = final_df[existing_cols]
    
    output_path = main_dir / OUTPUT_FILENAME
    final_df.to_csv(output_path)
    
    print("-" * 50)
    print("Processing complete!")
    print(f"Summary saved to: '{output_path}'")
    print("\nFinal Data Preview:")
    print(final_df.head())

if __name__ == '__main__':
    main()
