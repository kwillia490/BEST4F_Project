import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from scipy.integrate import trapezoid
import pathlib

# ==============================================================================
# --- 1. USER CONFIGURATION AREA ---
# ==============================================================================

MAIN_DIRECTORY = r'\BEST4F\Task_SALT\Saltwater'
X_LIMIT_INTEGRAL = 7.25
ION_DENSITY = 0.000356
TEMPERATURE = 300
PEAK_PROMINENCE = 0.05 
PLOT_IMAGE_FORMAT = 'tif'
OUTPUT_FILENAME = r'\BEST4F\Task_SALT\Saltwater\Saltwater_RDF_analysis_summary_060126.csv'

# --- Grouping for Plots by ION (Molecule2) ---
ION_PLOT_GROUPS = {
    'Ca': '*.rdf.Ca.dat',
    'Cl': '*.rdf.Cl.dat',
    'Mg': '*.rdf.Mg.dat',
    'Na': '*.rdf.Na.dat',
    'Salt': '*rdf.Salt.dat',
    'SO4': '*rdf.SO4.dat',
    'Water': '*.rdf.Water.dat',
    'rdfbyatom_Salt': '*rdfbyatom.Salt.dat'
}

# --- Grouping for Plots by SURFACTANT (Molecule1) ---
# Add any primary molecules you want to generate plots for to this list.
MOLECULE1_GROUPS = ['BDO', 'DEG', 'CBT', 'tEn', 'CAP', 'G8', 'L42', 'SBT']

# --- CHART TITLE TOGGLE & TEMPLATES ---
# Toggle between original dynamic labeling and a cleaner, condition-wide layout.
USE_CUSTOM_TITLE = True  # Set to True to use custom formats below, False for original convention
CONDITION_NAME = "Saltwater" # "Water", "Brackish", "Saltwater"

# Original format: "RDF Group: Ca for 502W"
CUSTOM_TITLE_ION_TEMPLATE = "RDFs for {group_name} in {condition}"

# Original format: "RDFs for tEn in 502W"
CUSTOM_TITLE_SURF_TEMPLATE = "RDFs for {molecule_name} in {condition}"

# =============================================================================
# --- FONT & TEXT STYLE CONTROL ---
# =============================================================================
GLOBAL_FONT_FAMILY = 'arial' 

# Chart Title Settings
CHART_TITLE_FONTSIZE = 55        
CHART_TITLE_WEIGHT = 'bold'      

# Axis Titles
AXIS_TITLE_FONTSIZE = 46
AXIS_TITLE_WEIGHT = 'bold'

# Tick Labels
TICK_LABEL_FONTSIZE = 46
TICK_LABEL_WEIGHT = 'normal'

# Legend Styling (Pushed horizontally below the plot)
LEGEND_FONTSIZE = 40
LEGEND_WEIGHT = 'normal'
LEGEND_FRAME_ON = False          
LEGEND_LOCATION = 'upper center'          # Anchor centering below the axes
LEGEND_BBOX_TO_ANCHOR = (0.5, -0.35)      # X=0.5 (center), Y=-0.35 (comfortable clearance below big fonts)
LEGEND_NCOL = 5                           # Arrange legend horizontally in 5 columns

# =============================================================================
# --- SPACING & CANVAS SIZE CONTROL ---
# =============================================================================
FIGURE_WIDTH = 20            
FIGURE_HEIGHT = 15            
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
LINE_THICKNESS = 4.0  # Controls the thickness of the plotted RDF lines

# --- NEW: Style Definitions for Consistent Plotting ---
# Define the exact color and line style for each component label.
# This maps both surfactants and ions to maintain strict consistency across conditions.
STYLE_MAPPINGS = {
    # Surfactants / Main Molecules
    'CAP': {'color': "#AA6944", 'linestyle': '-'},
    'SBT': {'color': "#4644AA", 'linestyle': '-'},
    'CBT': {'color': "#A244AA", 'linestyle': '-'},
    '11n': {'color': "#44AA55", 'linestyle': '-'},
    'tEn': {'color': "#44AA55", 'linestyle': '-'},
    'G8':  {'color': "#E782D1", 'linestyle': '-'},
    'CHT': {'color': "#6DA577", 'linestyle': '-'},
    'L42': {'color': '#CCBB44', 'linestyle': '-'},
    'BDO': {'color': '#66CCEE', 'linestyle': '-'},
    'DEG': {'color': '#AA3377', 'linestyle': '-'},
    
    # Ions / Water
    'Water': {'color': '#BBBBBB', 'linestyle': ':'},
    'WAT':   {'color': '#BBBBBB', 'linestyle': ':'},
    'Na':    {'color': '#004488', 'linestyle': ':'},
    'Na+':   {'color': '#004488', 'linestyle': ':'},
    'Cl':    {'color': "#96430B", 'linestyle': ':'},
    'Cl-':   {'color': "#96430B", 'linestyle': ':'},
    'SO4':   {'color': '#AAAA00', 'linestyle': ':'},
    'Ca':    {'color': '#E66100', 'linestyle': ':'},
    'CA':    {'color': '#E66100', 'linestyle': ':'},
    'Mg':    {'color': '#5D3A9B', 'linestyle': ':'},
    'MG':    {'color': '#5D3A9B', 'linestyle': ':'},
    'Salt':  {'color': '#000000', 'linestyle': '--'},
}

DEFAULT_STYLE = {'color': '#000000', 'linestyle': '-'}

# Apply base font parameters globally
plt.rcParams.update({
    'font.family': GLOBAL_FONT_FAMILY,
    'figure.dpi': 100,        
    'savefig.dpi': 300
})

# ==============================================================================
# --- 2. ANALYSIS AND PLOTTING FUNCTIONS ---
# ==============================================================================

def process_rdf_file(file_path: pathlib.Path, variable_name: str) -> dict:
    """Performs a full RDF analysis on a single data file."""
    try:
        df = pd.read_csv(file_path, sep=r'\s+', comment='#', header=None, names=['r', 'g(r)'])
        if df.empty or len(df) < 2: return None
        r_values, g_r_values = df['r'].to_numpy(), df['g(r)'].to_numpy()
        max_y_index = np.argmax(g_r_values)
        g_r_max, r_at_max = g_r_values[max_y_index], r_values[max_y_index]
        limit_mask = r_values <= X_LIMIT_INTEGRAL
        integral_up_to_limit = trapezoid(g_r_values[limit_mask], r_values[limit_mask])
        r_peak1, g_r_peak1, intE, r_valley1, g_r_valley1, cn_at_valley1 = [np.nan] * 6
        g_r_smoothed = np.convolve(g_r_values, np.ones(9)/9, mode='same')
        peak_indices, _ = find_peaks(g_r_smoothed, prominence=PEAK_PROMINENCE)
        valley_indices, _ = find_peaks(-g_r_smoothed, prominence=PEAK_PROMINENCE)
        if len(peak_indices) > 0 and len(valley_indices) > 0:
            first_peak_idx, first_valley_idx = peak_indices[0], valley_indices[0]
            r_peak1, g_r_peak1 = r_values[first_peak_idx], g_r_values[first_peak_idx]
            r_valley1, g_r_valley1 = r_values[first_valley_idx], g_r_values[first_valley_idx]
            intE = -1 * np.log(g_r_peak1) * 0.0019872 * TEMPERATURE if g_r_peak1 > 0 else np.nan
            integrand = 4 * np.pi * (r_values**2) * g_r_values * ION_DENSITY
            cn_full = np.cumsum(integrand) * np.mean(np.diff(r_values))
            cn_at_valley1 = cn_full[first_valley_idx]
        else:
            print(f"  - Note: No prominent peaks/valleys found for {file_path.name}.")
        return {'variable_name': variable_name, 'file_name': file_path.name, 'g(r)_max': g_r_max, 'r_at_g(r)_max_A': r_at_max, 'integral_to_limit': integral_up_to_limit, 'r_peak1_A': r_peak1, 'g(r)_peak1': g_r_peak1, 'interaction_energy_kcal_mol': intE, 'r_valley1_A': r_valley1, 'g(r)_valley1': g_r_valley1, 'coordination_num_at_valley1': cn_at_valley1}
    except Exception as e:
        print(f"  - An unexpected error occurred analyzing {file_path.name}: {e}"); return None

def create_ion_group_plots(analysis_dir: pathlib.Path, variable_name: str, plots_base_dir: pathlib.Path):
    """Creates plots grouped by Molecule2 (e.g., all interactions with 'Ca')."""
    output_dir = plots_base_dir / variable_name
    output_dir.mkdir(parents=True, exist_ok=True)
    for group_name, file_pattern in ION_PLOT_GROUPS.items():
        files_in_group = list(analysis_dir.glob(file_pattern))
        if not files_in_group: continue
        
        # Converted to subplots to handle figsize correctly
        fig, ax = plt.subplots(figsize=(FIGURE_WIDTH, FIGURE_HEIGHT))
        for i, file_path in enumerate(files_in_group):
            try:
                df = pd.read_csv(file_path, sep=r'\s+', comment='#', header=None, names=['r', 'g(r)'])
                if df.empty: continue
                label = file_path.name.split('.rdf')[0]
                
                # --- MODIFICATION: Find matching style dynamically ---
                style_info = STYLE_MAPPINGS.get(label, DEFAULT_STYLE)
                ax.plot(df['r'], df['g(r)'], label=label, linewidth=LINE_THICKNESS, **style_info)
            except Exception as e:
                print(f"    - Could not plot {file_path.name}: {e}")
                
        # --- MODIFICATION: Apply Dynamic Title Toggle logic ---
        if USE_CUSTOM_TITLE:
            title = CUSTOM_TITLE_ION_TEMPLATE.format(group_name=group_name, condition=CONDITION_NAME)
        else:
            title = f'RDF Group: {group_name} for {variable_name}'

        ax.set_title(title, fontsize=CHART_TITLE_FONTSIZE, fontweight=CHART_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, pad=TITLE_PAD)
        ax.set_xlabel('Distance, r (Å)', fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
        ax.set_ylabel('g(r)', fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
        
        plt.setp(ax.get_xticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
        plt.setp(ax.get_yticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
        
        # --- MODIFICATION: Make outer border (spines) and ticks bold ---
        for spine in ax.spines.values():
            spine.set_linewidth(AXIS_LINE_WIDTH)
        ax.tick_params(axis='both', which='major', pad=TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH)
        
        ax.axhline(1, color='gray', linestyle='--', linewidth=1.0) 
        ax.grid(False) # Removed dot matrix
        
        # Margins are handled entirely below the plot, no headroom extension needed
        current_ymin, current_ymax = ax.get_ylim()
        y_range = current_ymax - current_ymin
        ax.set_ylim(current_ymin, current_ymax + (y_range * 0.05))
        
        # Legend styled horizontally below plot area
        legend_prop = {'size': LEGEND_FONTSIZE, 'weight': LEGEND_WEIGHT, 'family': GLOBAL_FONT_FAMILY}
        ax.legend(loc=LEGEND_LOCATION, bbox_to_anchor=LEGEND_BBOX_TO_ANCHOR, 
                  prop=legend_prop, frameon=LEGEND_FRAME_ON, ncol=LEGEND_NCOL)
        
        plt.tight_layout()
        save_path = output_dir / f"{group_name}_group.{PLOT_IMAGE_FORMAT}"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
    print(f"  - Ion-grouped plots saved to '{output_dir.name}' directory.")

def create_molecule1_group_plots(analysis_dir: pathlib.Path, variable_name: str, plots_base_dir: pathlib.Path):
    """Creates plots grouped by Molecule1 (e.g., all interactions for 'BDO')."""
    output_dir = plots_base_dir / variable_name
    output_dir.mkdir(parents=True, exist_ok=True)
    for molecule_name in MOLECULE1_GROUPS:
        files_in_group = list(analysis_dir.glob(f'{molecule_name}.rdf.*.dat'))
        if not files_in_group: continue
        
        fig, ax = plt.subplots(figsize=(FIGURE_WIDTH, FIGURE_HEIGHT))
        for i, file_path in enumerate(files_in_group):
            try:
                df = pd.read_csv(file_path, sep=r'\s+', comment='#', header=None, names=['r', 'g(r)'])
                if df.empty: continue
                label = file_path.name.split('.rdf.')[1].replace('.dat', '') # Extracts Molecule2
                
                # --- MODIFICATION: Find matching style dynamically ---
                style_info = STYLE_MAPPINGS.get(label, DEFAULT_STYLE)
                ax.plot(df['r'], df['g(r)'], label=label, linewidth=LINE_THICKNESS, **style_info)
            except Exception as e:
                print(f"    - Could not plot {file_path.name}: {e}")
                
        # --- MODIFICATION: Apply Dynamic Title Toggle logic ---
        if USE_CUSTOM_TITLE:
            title = CUSTOM_TITLE_SURF_TEMPLATE.format(molecule_name=molecule_name, condition=CONDITION_NAME)
        else:
            title = f'RDFs for {molecule_name} in {variable_name}'

        ax.set_title(title, fontsize=CHART_TITLE_FONTSIZE, fontweight=CHART_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, pad=TITLE_PAD)
        ax.set_xlabel('Distance, r (Å)', fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
        ax.set_ylabel('g(r)', fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
        
        plt.setp(ax.get_xticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
        plt.setp(ax.get_yticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
        
        # --- MODIFICATION: Make outer border (spines) and ticks bold ---
        for spine in ax.spines.values():
            spine.set_linewidth(AXIS_LINE_WIDTH)
        ax.tick_params(axis='both', which='major', pad=TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH)
        
        ax.axhline(1, color='gray', linestyle='--', linewidth=1.0)
        ax.grid(False) # Removed dot matrix
        
        # Margins are handled entirely below the plot, no headroom extension needed
        current_ymin, current_ymax = ax.get_ylim()
        y_range = current_ymax - current_ymin
        ax.set_ylim(current_ymin, current_ymax + (y_range * 0.05))
        
        # Legend styled horizontally below plot area
        legend_prop = {'size': LEGEND_FONTSIZE, 'weight': LEGEND_WEIGHT, 'family': GLOBAL_FONT_FAMILY}
        ax.legend(loc=LEGEND_LOCATION, bbox_to_anchor=LEGEND_BBOX_TO_ANCHOR, 
                  prop=legend_prop, frameon=LEGEND_FRAME_ON, ncol=LEGEND_NCOL)
        
        plt.tight_layout()
        save_path = output_dir / f"{molecule_name}_group.{PLOT_IMAGE_FORMAT}"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
    print(f"  - Surfactant-grouped plots saved to '{output_dir.name}' directory.")

def main():
    main_dir = pathlib.Path(MAIN_DIRECTORY)
    if not main_dir.is_dir(): print(f"Error: Main directory not found at '{main_dir}'"); return
    
    plots_base_dir = main_dir / "Saltwater_RDF_Plots_060126"
    output_path = pathlib.Path(OUTPUT_FILENAME)
    print(f"\n--- Starting RDF Analysis and Plotting ---")
    all_rdf_files = list(main_dir.glob('**/Analysis/Cpptraj*/*rdf*.dat'))
    analysis_dirs = sorted(list(set(f.parent for f in all_rdf_files)))
    if not analysis_dirs: print("No RDF files found in any '**/Analysis/Cpptraj*/' subdirectories."); return
    print(f"Found {len(all_rdf_files)} RDF files across {len(analysis_dirs)} directories.")
    master_analysis_results = []
    
    for analysis_dir in analysis_dirs:
        try:
            variable_name = analysis_dir.parts[analysis_dir.parts.index('Analysis') - 1]
            print(f"\nProcessing Directory: {analysis_dir.relative_to(main_dir)} (Simulation: {variable_name})")
            
            # --- Call both plotting functions ---
            create_ion_group_plots(analysis_dir, variable_name, plots_base_dir)
            create_molecule1_group_plots(analysis_dir, variable_name, plots_base_dir)
            for file_path in analysis_dir.glob('*rdf*.dat'):
                result = process_rdf_file(file_path, variable_name)
                if result: master_analysis_results.append(result)
        except (ValueError, IndexError):
            print(f"  - Warning: Could not determine simulation folder name from path: {analysis_dir}. Skipping.")
    if master_analysis_results:
        report_df = pd.DataFrame(master_analysis_results)
        report_df = report_df[['variable_name', 'file_name'] + [c for c in report_df.columns if c not in ['variable_name', 'file_name']]]
        report_df.to_csv(output_path, index=False)
        print(f"\n--- Analysis complete. Report saved to '{output_path}' ---")
    else:
        print("\n--- Analysis complete, but no data was successfully analyzed. ---")

if __name__ == "__main__":
    main()
