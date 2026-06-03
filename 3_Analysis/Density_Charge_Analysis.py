import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import pathlib

# ==============================================================================
# --- 1. USER CONFIGURATION AREA ---
# ==============================================================================

MAIN_DIRECTORY = r'\BEST4F\Task_SALT\Water'
PLOT_WAT_DATA = True
PLOT_GAS_DATA = True

# --- Plot Naming & Labeling Conventions ---
# You can use the {filename} placeholder to dynamically inject the source file name.
CHART_TITLE_TEMPLATE = "{filename}" #"Density Profile for {filename}"
X_AXIS_TITLE = "Distribution along Z-axis (Å)"
Y_AXIS_TITLE = "Charge Density"

# =============================================================================
# --- FONT & TEXT STYLE CONTROL ---
# =============================================================================
GLOBAL_FONT_FAMILY = 'arial' # e.g., 'sans-serif', 'serif', 'arial', 'times new roman'

# Chart Title Settings
CHART_TITLE_FONTSIZE = 55        
CHART_TITLE_WEIGHT = 'bold'      # 'normal', 'bold', 'heavy', 'light', etc.

# Axis Titles (The main labels for X, Y)
AXIS_TITLE_FONTSIZE = 46
AXIS_TITLE_WEIGHT = 'bold'

# Tick Labels (The specific data numbers on the axes)
TICK_LABEL_FONTSIZE = 46
TICK_LABEL_WEIGHT = 'normal'

# Legend Styling (Pushed horizontally below the plot)
LEGEND_FONTSIZE = 40
LEGEND_WEIGHT = 'normal'
LEGEND_FRAME_ON = False          # Set to False to remove the outline box around the legend
LEGEND_LOCATION = 'upper center'          # Anchor centering below the axes
LEGEND_BBOX_TO_ANCHOR = (0.5, -0.35)      # X=0.5 (center), Y=-0.35 (comfortable clearance below big fonts)
LEGEND_NCOL = 5                           # Arrange legend horizontally in 3 columns

# =============================================================================
# --- SPACING & CANVAS SIZE CONTROL (Prevents Font Overlap) ---
# =============================================================================
FIGURE_WIDTH = 20            
FIGURE_HEIGHT = 12           

TITLE_PAD = 35               
LABEL_PAD = 30               
TICK_PAD = 15                

# =============================================================================
# --- AXIS & TICK STYLE CONTROL (Bolds the Borders and Ticks) ---
# =============================================================================
AXIS_LINE_WIDTH = 3.5        # Thickness of the solid plot border box (spines)
TICK_MARK_WIDTH = 3.5        # Thickness of the tick lines
TICK_MARK_LENGTH = 12.0      # Length of the tick marks (makes them stand out)

# =============================================================================
# --- LINE STYLE CONTROL ---
# =============================================================================
GLOBAL_LINE_THICKNESS = 4.0  # Adjust this value to make the lines thicker or thinner

# --- NEW: Style Definitions for Consistent Plotting ---
# Define the exact color and line style for each component label.
# Any label not in this map will use the DEFAULT_STYLE.
STYLE_MAPPINGS = {
    # Main Components
    'CAP': {'color': "#AA6944", 'linestyle': '-'},
    'SBT': {'color': "#4644AA", 'linestyle': '-'},
    'CBT': {'color': "#A244AA", 'linestyle': '-'},
    '11n': {'color': "#44AA55", 'linestyle': '-'},
    'G8':  {'color': "#E782D1", 'linestyle': '-'},
    'CHT': {'color': "#6DA577", 'linestyle': '-'},
    'L42': {'color': '#CCBB44', 'linestyle': '-'},
    'BDO': {'color': '#66CCEE', 'linestyle': '-'},
    'DEG': {'color': '#AA3377', 'linestyle': '-'},
    
    # Common Components
    'WAT': {'color': '#BBBBBB', 'linestyle': ':'},
    'GAS': {'color': '#997700', 'linestyle': ':'},
    
    # Ions
    'Na+': {'color': '#004488', 'linestyle': ':'},
    'Cl-': {'color': "#96430BA9", 'linestyle': ':'},
    'SO4': {'color': '#AAAA00', 'linestyle': ':'},
    'CA':  {'color': '#E66100', 'linestyle': ':'},
    'MG':  {'color': '#5D3A9B', 'linestyle': ':'},
    # Combined Interfaces (can have their own unique style)
    'CAP,G8,DEG':      {'color': '#000000', 'linestyle': '--'},
    'SBT,G8,CHT':      {'color': '#000000', 'linestyle': '--'},
    'SBT,L42,G8,CHT':  {'color': '#000000', 'linestyle': '--'},
    'CBT,BDO,DEG':     {'color': '#000000', 'linestyle': '--'},
    'CBT,BDO,DEG,L42': {'color': '#000000', 'linestyle': '--'},
    '11n,G8,DEG':      {'color': '#000000', 'linestyle': '--'},
}

DEFAULT_STYLE = {'color': '#000000', 'linestyle': '-'}

# --- Unified Column Definition (No changes needed here) ---
COLUMN_CONFIG = {
    "CAP-G8-DEG": {'CAP': ':CAP', 'G8': ':G8', 'DEG': ':DEG', 'WAT': ':WAT', 'GAS': ':GAS', 'CAP,G8,DEG': ':CAP,G8,DEG', 'Na+': ':Na+', 'Cl-': ':Cl-', 'SO4': ':SO4', 'CA': ':CA', 'MG': ':MG'},
    "SBT-G8-CHT": {'SBT': ':SBT', 'G8': ':G8', 'CHT': ':CHT', 'WAT': ':WAT', 'GAS': ':GAS', 'SBT,G8,CHT': ':SBT,G8,CHT', 'Na+': ':Na+', 'Cl-': ':Cl-', 'SO4': ':SO4', 'CA': ':CA', 'MG': ':MG'},
    "SBT-L42-G8-CHT": {'SBT': ':SBT', 'L42': ':L42', 'G8': ':G8', 'CHT': ':CHT', 'WAT': ':WAT', 'GAS': ':GAS', 'SBT,L42,G8,CHT': ':SBT,L42,G8,CHT', 'Na+': ':Na+', 'Cl-': ':Cl-', 'SO4': ':SO4', 'CA': ':CA', 'MG': ':MG'},
    "CBT-BDO-DEG": {'CBT': ':CBT', 'BDO': ':BDO', 'DEG': ':DEG', 'WAT': ':WAT', 'GAS': ':GAS', 'CBT,BDO,DEG': ':CBT,BDO,DEG', 'Na+': ':Na+', 'Cl-': ':Cl-', 'SO4': ':SO4', 'CA': ':CA', 'MG': ':MG'},
    "CBT-BDO-DEG-L42": {'CBT': ':CBT', 'BDO': ':BDO', 'DEG': ':DEG', 'L42': ':L42', 'WAT': ':WAT', 'GAS': ':GAS', 'CBT,BDO,DEG,L42': ':CBT,BDO,DEG,L42', 'Na+': ':Na+', 'Cl-': ':Cl-', 'SO4': ':SO4', 'CA': ':CA', 'MG': ':MG'},
    "11n-G8-DEG": {'11n': ':tEn', 'G8': ':G8', 'DEG': ':DEG', 'WAT': ':WAT', 'GAS': ':GAS', '11n,G8,DEG': ':tEn,G8,DEG', 'Na+': ':Na+', 'Cl-': ':Cl-', 'SO4': ':SO4', 'CA': ':CA', 'MG': ':MG'}
}

PLOT_IMAGE_FORMAT = 'tif'

# Apply base font parameters globally
plt.rcParams.update({
    'font.family': GLOBAL_FONT_FAMILY,
    'figure.dpi': 100,        
    'savefig.dpi': 300
})

# ==============================================================================
# --- 2. PLOTTING FUNCTIONS ---
# ==============================================================================

def find_best_match_in_header(source_name, header_names):
    """Finds the best matching column, ignoring sd() and handling combined names."""
    if source_name in header_names: return source_name
    components = source_name.strip(':').split(',')
    best_match, max_score = None, 0
    for header_name in header_names:
        if header_name.startswith('sd('): continue
        score = sum(1 for comp in components if comp in header_name)
        if score > max_score: max_score, best_match = score, header_name
    return best_match if max_score > 0 else None

def plot_density_data(file_path, data_array, config, column_map, save_dir):
    """Generates and saves a density plot using consistent, mapped styles."""
    fig, ax = plt.subplots(figsize=(FIGURE_WIDTH, FIGURE_HEIGHT))
    x_values = data_array[:, 0]
    
    items_to_plot = config.items()
    if not PLOT_WAT_DATA: items_to_plot = [item for item in items_to_plot if item[0] != 'WAT']
    if not PLOT_GAS_DATA: items_to_plot = [item for item in items_to_plot if item[0] != 'GAS']
    print("  - Plotting data:")
    for label, source_name in items_to_plot:
        actual_col_name = find_best_match_in_header(source_name, column_map.keys())
        if not actual_col_name: continue
            
        col_idx = column_map[actual_col_name]
        print(f"    - Label '{label}' -> Using header column '{actual_col_name}' (Index: {col_idx})")
        
        y_values = data_array[:, col_idx]
        
        # --- MODIFICATION: Look up style from the STYLE_MAPPINGS dictionary and apply thickness ---
        style_info = STYLE_MAPPINGS.get(label, DEFAULT_STYLE)
        
        ax.plot(x_values, y_values, label=label, linewidth=GLOBAL_LINE_THICKNESS, **style_info)
        
    title = CHART_TITLE_TEMPLATE.format(filename=file_path.stem)
    save_path = save_dir / f"{file_path.stem}.{PLOT_IMAGE_FORMAT}"
    
    # --- MODIFICATION: Apply explicit font settings with paddings ---
    ax.set_title(title, fontsize=CHART_TITLE_FONTSIZE, fontweight=CHART_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, pad=TITLE_PAD)
    ax.set_xlabel(X_AXIS_TITLE, fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
    ax.set_ylabel(Y_AXIS_TITLE, fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
    
    plt.setp(ax.get_xticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
    plt.setp(ax.get_yticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
    
    # --- MODIFICATION: Make the plot border (spines) bold ---
    for spine in ax.spines.values():
        spine.set_linewidth(AXIS_LINE_WIDTH)

    # --- MODIFICATION: Make the tick marks bold and longer ---
    ax.tick_params(axis='both', which='major', pad=TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH)
    
    # Grid disabled explicitly
    ax.grid(False)
    
    # Minimal vertical headroom since legend is completely external
    current_ymin, current_ymax = ax.get_ylim()
    y_range = current_ymax - current_ymin
    ax.set_ylim(current_ymin, current_ymax + (y_range * 0.05))
    
    # Legend styled horizontally below plot area
    legend_prop = {'size': LEGEND_FONTSIZE, 'weight': LEGEND_WEIGHT, 'family': GLOBAL_FONT_FAMILY}
    ax.legend(loc=LEGEND_LOCATION, bbox_to_anchor=LEGEND_BBOX_TO_ANCHOR, 
              prop=legend_prop, frameon=LEGEND_FRAME_ON, ncol=LEGEND_NCOL)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close(fig)

def get_config_for_header(header_names):
    """Selects the best configuration from COLUMN_CONFIG based on the file header."""
    best_match_key, max_score = None, -1
    for config_key, config_dict in COLUMN_CONFIG.items():
        score = sum(1 for source_name in config_dict.values() if find_best_match_in_header(source_name, header_names))
        if score > max_score:
            max_score, best_match_key = score, config_key
    return COLUMN_CONFIG.get(best_match_key)

def main():
    main_dir = pathlib.Path(MAIN_DIRECTORY)
    if not main_dir.is_dir():
        print(f"Error: Main directory not found at '{main_dir}'"); return
        
    file_pattern = '*.Partial.Charge.Density*.dat'
    output_suffix = 'Water_Partial_Charge_060126'
    plots_output_dir = main_dir / f"{output_suffix}_Density_Plots"
    plots_output_dir.mkdir(exist_ok=True)
    
    print(f"\n--- Starting Plotting for {output_suffix} ({file_pattern}) ---")
    dat_files = list(main_dir.glob(f'**/Analysis/Cpptraj*/{file_pattern}'))
    
    if not dat_files:
        print(f"No '{file_pattern}' files found."); return
        
    print(f"Found {len(dat_files)} files to process.")
    
    for file_path in dat_files:
        print(f"\nProcessing file: {file_path.name}")
        try:
            header_line = ""
            with open(file_path, 'r') as f:
                for line in f:
                    if line.startswith('#'): header_line = line.strip(); break
            if not header_line: print("  - Error: No header line found. Skipping."); continue
            
            header_names, column_map = header_line.split(), {name: i for i, name in enumerate(header_line.split())}
            data_array = pd.read_csv(file_path, sep=r'\s+', comment='#', header=None).to_numpy()
        except Exception as e:
            print(f"  - Error reading file: {e}. Skipping."); continue
        
        config = get_config_for_header(header_names)
        if not config: print("  - Warning: No matching configuration found for this file. Skipping."); continue
        
        plot_density_data(file_path, data_array, config, column_map, plots_output_dir)
        print(f"  - Plot saved to '{plots_output_dir.name}' directory.")
        
    print("\n--- Plotting complete. ---")

if __name__ == "__main__":
    main()
