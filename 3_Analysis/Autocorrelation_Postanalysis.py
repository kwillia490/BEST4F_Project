import os
import pathlib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# ==============================================================================
# --- 1. USER CONFIGURATION AREA ---
# ==============================================================================

# Directory containing the root of your formulation/simulation folders
# (e.g., pointing to F2.1.1_Saltwater will automatically scan its subdirectories)
INPUT_DIRECTORY = r'\BEST4F\Task_SALT\AutoCorrelation\F2.1.3_Water'

# The specific subdirectories to hunt for inside your folders
TARGET_SUBDIRS = ["3_A", "5_A", "7_A"]

PLOT_IMAGE_FORMAT = 'svg'  # 'png', 'svg', 'tif', 'pdf'

# --- Component Definitions ---
TARGET_SURFACTANT = "CBT"
CO_SURFACTANTS = ["DEG", "BDO"]
SALT_IONS = ["Na", "Cl", "CA", "MG", "SO4"]

# --- PLOT LIMIT CONTROL ---
# Limit the X-axis (Time in ps) to avoid tail-end noise by plotting only a percentage.
# 0.60 = Plot only the first 60% of the trajectory.
PLOT_RANGE_PERCENTAGE = 0.60

# --- CHART TITLE TOGGLE & TEMPLATES ---
# Toggle between original dynamic labeling and a cleaner, condition-wide layout.
USE_CUSTOM_TITLE = True  # Set to True to use custom format below, False for original convention
CONDITION_NAME = "Water" # "Water", "Brackish", "Saltwater"

# Original format: f"{TARGET_SURFACTANT} Autocorrelation Functions ({ion} System)"
CUSTOM_TITLE_TEMPLATE = "{target_surf} Autocorrelations in {condition}" #"{target_surf} Autocorrelations in {condition} ({ion} System)"

# =============================================================================
# --- FONT & TEXT STYLE CONTROL ---
# =============================================================================
GLOBAL_FONT_FAMILY = 'arial' # e.g., 'sans-serif', 'serif', 'arial', 'times new roman'

# Chart Title Settings
CHART_TITLE_FONTSIZE = 55        
CHART_TITLE_WEIGHT = 'bold'      

# Axis Titles (The main labels for X, Y)
AXIS_TITLE_FONTSIZE = 46
AXIS_TITLE_WEIGHT = 'bold'

# Tick Labels (The specific data numbers on the axes)
TICK_LABEL_FONTSIZE = 46
TICK_LABEL_WEIGHT = 'normal'

# Legend Styling (Pushed horizontally below the plot)
LEGEND_FONTSIZE = 40
LEGEND_WEIGHT = 'normal'
LEGEND_FRAME_ON = False              # False removes the grey outline box
LEGEND_LOCATION = 'upper center'      # Anchor point for the legend
LEGEND_BBOX_TO_ANCHOR = (0.5, -0.35) # X=0.5 (center), Y=-0.35 (comfortable clearance below big fonts)
LEGEND_NCOL = 3                      # Arrange legend horizontally in 3 columns

# =============================================================================
# --- SPACING & CANVAS SIZE CONTROL ---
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
GLOBAL_LINE_THICKNESS = 4.0  

# Styles and colors will be assigned in order to: Itself, Water, CoSurfs, Ion
LINE_STYLES = ['-', '--', '-.', ':', (0, (3, 1, 1, 1)), (0, (5, 10))]
COLOR_PALETTE = ['#000000', '#4477AA', '#EE6677', '#228833', '#CCBB44', '#AA3377']

# Apply base font parameters globally
plt.rcParams.update({
    'font.family': GLOBAL_FONT_FAMILY,
    'figure.dpi': 100,        
    'savefig.dpi': 300
})

# =============================================================================
# --- 2. PLOTTING SCRIPT LOGIC ---
# =============================================================================

def plot_kinetics_for_directory(data_dir, output_dir, formulation_name, subdir_name):
    """Processes all target files inside a found 3_A, 5_A, or 7_A folder."""
    
    for ion in SALT_IONS:
        # Define the exact files and legend labels we want to plot on this graph
        interactions_to_plot = [
            (f"{TARGET_SURFACTANT}_{TARGET_SURFACTANT}", f"{TARGET_SURFACTANT} - {TARGET_SURFACTANT}"),
            (f"{TARGET_SURFACTANT}_WAT", f"{TARGET_SURFACTANT} - Water")
        ]
        
        # Add co-surfactants dynamically
        for cosurf in CO_SURFACTANTS:
            interactions_to_plot.append(
                (f"{TARGET_SURFACTANT}_{cosurf}", f"{TARGET_SURFACTANT} - {cosurf}")
            )
            
        # Add the specific ion
        interactions_to_plot.append(
            (f"{ion}_{TARGET_SURFACTANT}", f"{TARGET_SURFACTANT} - {ion}")
        )
        
        fig, ax = plt.subplots(figsize=(FIGURE_WIDTH, FIGURE_HEIGHT))
        lines_plotted = 0
        
        for idx, (file_prefix, label) in enumerate(interactions_to_plot):
            file_path = data_dir / f"{file_prefix}_kinetics.dat"
            
            if not file_path.exists():
                print(f"    - Warning: Missing data file '{file_path.name}'. Skipping line.")
                continue
                
            try:
                # Read the kinetics.dat file (Space-separated, skip header starting with '#')
                df = pd.read_csv(file_path, sep=r'\s+', comment='#', header=None, 
                                 names=['Time', 'Autocorr', 'Continuous'])
                
                if df.empty:
                    continue
                    
                time_vals = df['Time'].to_numpy()
                autocorr_vals = df['Autocorr'].to_numpy()
                
                # Apply Percentage Limit Cutoff
                max_idx = int(len(time_vals) * PLOT_RANGE_PERCENTAGE)
                time_vals = time_vals[:max_idx]
                autocorr_vals = autocorr_vals[:max_idx]
                
                # Determine styling
                color = COLOR_PALETTE[idx % len(COLOR_PALETTE)]
                style = LINE_STYLES[idx % len(LINE_STYLES)]
                
                ax.plot(time_vals, autocorr_vals, label=label, 
                        color=color, linestyle=style, linewidth=GLOBAL_LINE_THICKNESS)
                lines_plotted += 1
                
            except Exception as e:
                print(f"    - Error reading {file_path.name}: {e}")
                
        if lines_plotted == 0:
            plt.close(fig)
            continue
            
        # --- Formatting with Explicit Text Styles ---
        if USE_CUSTOM_TITLE:
            title = CUSTOM_TITLE_TEMPLATE.format(target_surf=TARGET_SURFACTANT, condition=CONDITION_NAME, ion=ion)
        else:
            title = f"{TARGET_SURFACTANT} Autocorrelation Functions ({ion} System)"
            
        ax.set_title(title, fontsize=CHART_TITLE_FONTSIZE, fontweight=CHART_TITLE_WEIGHT, 
                     family=GLOBAL_FONT_FAMILY, pad=TITLE_PAD)
                     
        ax.set_xlabel('Time (ps)', fontsize=AXIS_TITLE_FONTSIZE, 
                      fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
        ax.set_ylabel('Correlation Probability C(t)', fontsize=AXIS_TITLE_FONTSIZE, 
                      fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
        
        plt.setp(ax.get_xticklabels(), fontsize=TICK_LABEL_FONTSIZE, 
                 fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
        plt.setp(ax.get_yticklabels(), fontsize=TICK_LABEL_FONTSIZE, 
                 fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
        
        # --- MODIFICATION: Make the plot border (spines) bold ---
        for spine in ax.spines.values():
            spine.set_linewidth(AXIS_LINE_WIDTH)

        # --- MODIFICATION: Make the tick marks bold and longer ---
        ax.tick_params(axis='both', which='major', pad=TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH)

        # Keep Y max at 1.05 and start X at 0
        ax.set_ylim(0, 1.05) 
        ax.set_xlim(left=0)  
        
        # Ensure no grid matrix is drawn
        ax.grid(False)
        
        # Apply legend styling completely outside the plot
        legend_prop = {'size': LEGEND_FONTSIZE, 'weight': LEGEND_WEIGHT, 'family': GLOBAL_FONT_FAMILY}
        ax.legend(loc=LEGEND_LOCATION, bbox_to_anchor=LEGEND_BBOX_TO_ANCHOR, 
                  prop=legend_prop, frameon=LEGEND_FRAME_ON, ncol=LEGEND_NCOL)
        
        # Use bbox_inches='tight' to ensure the external legend is not clipped during save
        save_path = output_dir / f"{TARGET_SURFACTANT}_{ion.replace('+','').replace('-','')}_Autocorrelation.{PLOT_IMAGE_FORMAT}"
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f"  -> Saved plot locally: {save_path}")

def main():
    input_dir = pathlib.Path(INPUT_DIRECTORY)
    
    if not input_dir.is_dir():
        print(f"Error: Input directory not found at '{input_dir}'")
        return
        
    print(f"--- Starting Autocorrelation Subdirectory Hunt ---")
    
    # Traverse the directory tree using os.walk
    folders_processed = 0
    for root, dirs, files in os.walk(input_dir):
        current_path = pathlib.Path(root)
        
        # Check if the current folder is one of our targets (3_A, 5_A, 7_A)
        if current_path.name in TARGET_SUBDIRS:
            formulation_name = current_path.parent.name
            print(f"\nProcessing Group: {formulation_name} -> {current_path.name}")
            
            # PASS 'current_path' AS BOTH the input data directory AND output plot directory
            plot_kinetics_for_directory(current_path, current_path, formulation_name, current_path.name)
            folders_processed += 1
            
    if folders_processed == 0:
        print(f"\n[!] Could not find any directories named {TARGET_SUBDIRS} inside '{INPUT_DIRECTORY}'.")
    else:
        print(f"\n--- Plotting complete across {folders_processed} subdirectories. ---")

if __name__ == "__main__":
    main()
