import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d import Axes3D

# =============================================================================
# --- CONFIGURATION AND CONTROL VARIABLES ---
# =============================================================================

# --- PLOT TYPE CONTROL ---
PLOT_TYPE = "2D"  # Toggle between "2D" and "3D"

# --- SORTING CONTROL ---
# Defines the order of subdirectories to map from lightest to darkest color shade.
SUBDIR_SORT_ORDER = ["Water", "Brackish", "Saltwater"]

# --- SPACING CONTROL ---
# Controls the gap between surface groups (HB1, HB2, etc.) in 2D mode (0.2 = 20% gap).
SURFACE_GROUP_GAP = 0.2 

# Controls spacing between surfaces on the Y-axis in 3D mode.
Y_AXIS_SPACING = 1.5 

# File Search Settings
TARGET_CSV_NAME = r"HB_summary_calculated.csv".lower()  
#TARGET_CSV_NAME = r"LIE_summary_EELEC_EVDW.csv".lower()  
ROOT_DIRECTORY = r"\BEST4F\Task_SALT" # <-- UPDATE THIS 
OUTPUT_DIRECTORY = r"\Articles_Drafts\Article_4_KW\Test" # <-- WHERE TO SAVE IMAGE

# Data Extraction Settings
VARIABLE_COL = "variable_name"
TARGET_VARIABLES = ["502W", "F2.1.1", "RefAFFF"] 
SURFACE_COLS = ["HB1[UU]", "HB2[UU]", "HB3[UU]"]
#SURFACE_COLS = ["SurfA-Surf", "SurfB-Surf", "SurfC-Surf"]

# --- CUSTOM TICK LABELS ---
X_TICK_LABELS = ["502W", "CBTForm", "RefAFFF"] 
Y_TICK_LABELS = ["Main Surfactant HB", "Co-Surfactant 1 HB", "Co-Surfactant 2 HB"]
#Y_TICK_LABELS = ["Main Surfactant LIE", "Co-Surfactant 1 LIE", "Co-Surfactant 2 LIE"]

# --- COLOR CONTROL ---
SURFACE_COLOR_SCHEMES = {
    "HB1[UU]": plt.cm.Blues,   
    "HB2[UU]": plt.cm.Reds,    
    "HB3[UU]": plt.cm.Greens,
    "SurfA-Surf": plt.cm.Blues,   
    "SurfB-Surf": plt.cm.Reds,    
    "SurfC-Surf": plt.cm.Greens   
}

# --- TRANSPARENCY CONTROL ---
ENABLE_FRONT_TRANSPARENCY = False 
FRONT_ALPHA_VALUE = 0.25         
STANDARD_ALPHA_VALUE = 0.90      

# Plot Naming Conventions
#CHART_TITLE = "Linear Interaction Energies Across Conditions" #"Hydrogen Bonding Across Conditions"
CHART_TITLE = "" #"Linear Interaction Energies Across Conditions"
X_AXIS_TITLE = "Formulations"
Y_AXIS_TITLE = "Surfactant Interactions"
Z_AXIS_TITLE = "Hydrogen Bonding"
#Z_AXIS_TITLE = "LIE (kcal/mol)"
LEGEND_TITLE = "Condition"

# =============================================================================
# --- FONT & TEXT STYLE CONTROL ---
# =============================================================================
GLOBAL_FONT_FAMILY = 'arial'

# Chart Title Settings
CHART_TITLE_FONTSIZE = 55        
CHART_TITLE_WEIGHT = 'bold'      # 'normal', 'bold', 'heavy', etc.
CHART_TITLE_PAD = 20             
CHART_TITLE_Y = 1.0              

# Axis Titles (The main labels for X, Y, Z)
AXIS_TITLE_FONTSIZE = 48
AXIS_TITLE_WEIGHT = 'bold'

# Tick Labels (The specific data names on the axes)
TICK_LABEL_FONTSIZE = 46
TICK_LABEL_WEIGHT = 'normal'
X_TICK_ROTATION = 0             # Angle of the X-axis text
X_TICK_ALIGN = 'center'           # 'center', 'left', 'right'

# Legend Styling (Configured to sit horizontally below the chart)
LEGEND_FONTSIZE = 24
LEGEND_TITLE_FONTSIZE = 46
LEGEND_TITLE_WEIGHT = 'bold'
LEGEND_LOC = 'upper center'                # Anchoring point
LEGEND_BBOX_TO_ANCHOR = (0.5, -0.30)       # X=0.5 (center), Y=-0.30 (comfortably below massive ticks)
LEGEND_NCOL = 3                            # Puts legend into 3 horizontal columns
LEGEND_FRAME_ON = False          # Set to False to remove the grey outline box

# Tick Label Padding Control 
X_TICK_PAD = 10
Y_TICK_PAD = 10
Z_TICK_PAD = 10

# --- IMAGE CLIPPING PREVENTER ---
AUTO_FIT_IMAGE = True # Set True to auto-expand image bounds so nothing is clipped.
# If False, relies on manual margins below:
MARGIN_LEFT = 0.15   
MARGIN_RIGHT = 0.85  
MARGIN_BOTTOM = 0.15 
MARGIN_TOP = 0.90    

# =============================================================================
# --- AXIS & TICK STYLE CONTROL (Bolds the Borders and Ticks) ---
# =============================================================================
AXIS_LINE_WIDTH = 3.5        # Thickness of the solid plot border box (spines)
TICK_MARK_WIDTH = 3.5        # Thickness of the tick lines
TICK_MARK_LENGTH = 12.0      # Length of the tick marks (makes them stand out)

# 3D Bar Dimensions 
BAR_WIDTH = 0.15 
BAR_DEPTH = 0.4  

# =============================================================================
# --- SCRIPT LOGIC ---
# =============================================================================

# Apply base parameters
plt.rcParams.update({
    'font.family': GLOBAL_FONT_FAMILY,
    'figure.dpi': 100,        
    'savefig.dpi': 300
})

def is_front_corner(x_idx, y_idx, total_x, total_y):
    return (x_idx == 0) and (y_idx == 0)

def generate_grouped_bar_chart():
    print("--- STARTING DIRECTORY SCAN ---")
    valid_datasets = []
    
    for root, dirs, files in os.walk(ROOT_DIRECTORY):
        lower_files = [f.lower() for f in files]
        if TARGET_CSV_NAME in lower_files:
            actual_filename = files[lower_files.index(TARGET_CSV_NAME)]
            file_path = os.path.join(root, actual_filename)
            subdir_name = os.path.basename(root)
            try:
                df = pd.read_csv(file_path)
                
                if VARIABLE_COL not in df.columns:
                    continue
                
                missing_surfs = [col for col in SURFACE_COLS if col not in df.columns]
                if missing_surfs:
                    continue
                
                found_vars = df[VARIABLE_COL].unique()
                matched_vars = [v for v in TARGET_VARIABLES if v in found_vars]
                
                if not matched_vars:
                    continue
                
                df = df[df[VARIABLE_COL].isin(TARGET_VARIABLES)]
                valid_datasets.append((subdir_name, df))
                    
            except Exception as e:
                print(f"  -> [ERROR] Failed to read {file_path}: {e}")

    num_subdirs = len(valid_datasets)
    
    if num_subdirs == 0:
        print("\n[!] No valid data found to plot. Please check your config settings.")
        return

    # --- Fixed Sorting Logic (Longest-Match Algorithm) ---
    def get_sort_key(item):
        name = item[0].lower()
        best_idx = 999
        max_len = 0
        for idx, ordered_name in enumerate(SUBDIR_SORT_ORDER):
            if ordered_name.lower() in name and len(ordered_name) > max_len:
                best_idx = idx
                max_len = len(ordered_name)
        return best_idx

    valid_datasets.sort(key=get_sort_key)

    # --- Setup Figure ---
    fig = plt.figure(figsize=(14, 10))
    
    if PLOT_TYPE == "3D":
        ax = fig.add_subplot(111, projection='3d')
    else:
        ax = fig.add_subplot(111)

    total_x_vars = len(TARGET_VARIABLES)
    total_y_surfs = len(SURFACE_COLS)
    
    x_indices = np.arange(total_x_vars)
    
    # 3D vs 2D Spacing Initialization
    if PLOT_TYPE == "3D":
        y_indices = np.arange(total_y_surfs) * Y_AXIS_SPACING
        total_group_width = num_subdirs * BAR_WIDTH
        start_offset = -(total_group_width / 2) + (BAR_WIDTH / 2)
    else:
        y_indices = np.arange(total_y_surfs)
        space_per_surf = 0.8 / total_y_surfs
        gap_per_surf = space_per_surf * SURFACE_GROUP_GAP
        usable_space_per_surf = space_per_surf - gap_per_surf
        width_2d = usable_space_per_surf / num_subdirs

    # --- Plotting ---
    for i, (subdir_name, df) in enumerate(valid_datasets):
        if PLOT_TYPE == "3D":
            x_offset = start_offset + (i * BAR_WIDTH)
        
        if num_subdirs > 1:
            shade_intensity = 0.4 + (i * (0.5 / (num_subdirs - 1)))
        else:
            shade_intensity = 0.6 

        for x_idx, var_name in enumerate(TARGET_VARIABLES):
            row = df[df[VARIABLE_COL] == var_name]
            if row.empty:
                continue 
                
            for y_idx, surf_col in enumerate(SURFACE_COLS):
                z_height = row[surf_col].values[0]
                if pd.isna(z_height):
                    continue 
                
                cmap = SURFACE_COLOR_SCHEMES.get(surf_col, plt.cm.viridis)
                bar_color = cmap(shade_intensity)
                
                if PLOT_TYPE == "3D":
                    x_pos = x_indices[x_idx] + x_offset
                    y_pos = y_indices[y_idx] - (BAR_DEPTH / 2) 
                    z_pos = 0 
                    
                    if ENABLE_FRONT_TRANSPARENCY and is_front_corner(x_idx, y_idx, total_x_vars, total_y_surfs):
                        current_alpha = FRONT_ALPHA_VALUE
                    else:
                        current_alpha = STANDARD_ALPHA_VALUE
                    
                    ax.bar3d(x_pos, y_pos, z_pos, 
                             BAR_WIDTH, BAR_DEPTH, z_height,
                             color=bar_color, edgecolor='black', linewidth=0.5, 
                             alpha=current_alpha, zsort='average')
                else:
                    block_start = x_indices[x_idx] - 0.4
                    surf_group_start = block_start + (y_idx * space_per_surf) + (gap_per_surf / 2)
                    x_pos = surf_group_start + (i * width_2d) + (width_2d / 2)
                    
                    ax.bar(x_pos, z_height, width=width_2d, color=bar_color, 
                           edgecolor='black', linewidth=0.8, alpha=STANDARD_ALPHA_VALUE, zorder=3)

    # --- Generate Combined Legend ---
    y_labels_to_plot = Y_TICK_LABELS if len(Y_TICK_LABELS) == len(SURFACE_COLS) else SURFACE_COLS
    combined_handles = []
    combined_labels = []
    for y_idx, surf_col in enumerate(SURFACE_COLS):
        cmap = SURFACE_COLOR_SCHEMES.get(surf_col, plt.cm.viridis)
        for i, (subdir_name, _) in enumerate(valid_datasets):
            if num_subdirs > 1:
                shade_intensity = 0.4 + (i * (0.5 / (num_subdirs - 1)))
            else:
                shade_intensity = 0.6 
                
            bar_color = cmap(shade_intensity)
            proxy = Rectangle((0, 0), 1, 1, fc=bar_color, edgecolor='black', alpha=STANDARD_ALPHA_VALUE)
            
            surf_label = y_labels_to_plot[y_idx]
            combined_handles.append(proxy)
            combined_labels.append(f"{surf_label} ({subdir_name})")

    # --- Formatting with Explicit Text Styles ---
    ax.set_title(CHART_TITLE, pad=CHART_TITLE_PAD, 
                 fontsize=CHART_TITLE_FONTSIZE, fontweight=CHART_TITLE_WEIGHT, 
                 family=GLOBAL_FONT_FAMILY, y=CHART_TITLE_Y)

    # Set X-Axis
    ax.set_xticks(x_indices)
    x_labels_to_plot = X_TICK_LABELS if len(X_TICK_LABELS) == len(TARGET_VARIABLES) else TARGET_VARIABLES
    ax.set_xticklabels(x_labels_to_plot, rotation=X_TICK_ROTATION, ha=X_TICK_ALIGN,
                       fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
    ax.set_xlabel(X_AXIS_TITLE, labelpad=20 + X_TICK_PAD, 
                  fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY)
    ax.tick_params(axis='x', pad=X_TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH) # Bold ticks
    
    # Legend Text Properties
    legend_prop = {'size': LEGEND_FONTSIZE, 'family': GLOBAL_FONT_FAMILY}
    title_prop = {'size': LEGEND_TITLE_FONTSIZE, 'weight': LEGEND_TITLE_WEIGHT, 'family': GLOBAL_FONT_FAMILY}

    # --- MODIFICATION: Make the 2D plot border (spines) bold ---
    if PLOT_TYPE != "3D":
        for spine in ax.spines.values():
            spine.set_linewidth(AXIS_LINE_WIDTH)

    if PLOT_TYPE == "3D":
        # Set Y-Axis
        ax.set_yticks(y_indices)
        ax.set_yticklabels(y_labels_to_plot, fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
        ax.set_ylabel(Y_AXIS_TITLE, labelpad=20 + Y_TICK_PAD, 
                      fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY)
        ax.tick_params(axis='y', pad=Y_TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH) # Bold ticks
        
        # Set Z-Axis
        ax.set_zlabel(Z_AXIS_TITLE, labelpad=15 + Z_TICK_PAD,
                      fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY)
        ax.tick_params(axis='z', labelsize=TICK_LABEL_FONTSIZE, pad=Z_TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH) # Bold ticks
        ax.view_init(elev=25, azim=55)
        
        if combined_handles:
            ax.legend(combined_handles, combined_labels, title=LEGEND_TITLE, 
                      loc=LEGEND_LOC, bbox_to_anchor=LEGEND_BBOX_TO_ANCHOR, 
                      frameon=LEGEND_FRAME_ON, prop=legend_prop, title_fontproperties=title_prop,
                      ncol=LEGEND_NCOL) 
    else:
        # For 2D, the numerical values are on the Y axis
        ax.set_ylabel(Z_AXIS_TITLE, labelpad=20 + Z_TICK_PAD,
                      fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY)
        
        plt.setp(ax.get_yticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
        ax.tick_params(axis='y', pad=Y_TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH) # Bold ticks
        
        if combined_handles:
            ax.legend(combined_handles, combined_labels, title=LEGEND_TITLE, 
                      loc=LEGEND_LOC, bbox_to_anchor=LEGEND_BBOX_TO_ANCHOR, 
                      frameon=LEGEND_FRAME_ON, prop=legend_prop, title_fontproperties=title_prop,
                      ncol=LEGEND_NCOL)

    # --- Save Execution ---
    os.makedirs(OUTPUT_DIRECTORY, exist_ok=True)
    
    # Check what data is being analyzed to define the output filename prefix
    data_prefix = "HB" if "hb" in TARGET_CSV_NAME.lower() else "LIE"
    output_filename = f"{data_prefix}_{PLOT_TYPE.lower()}_bar_chart.svg"
    output_filepath = os.path.join(OUTPUT_DIRECTORY, output_filename)
    
    # Auto-fit bounds or use manual bounds based on user configuration
    if AUTO_FIT_IMAGE:
        plt.savefig(output_filepath, bbox_inches='tight', pad_inches=0.2)
    else:
        fig.subplots_adjust(left=MARGIN_LEFT, right=MARGIN_RIGHT, bottom=MARGIN_BOTTOM, top=MARGIN_TOP)
        plt.savefig(output_filepath)
        
    print(f"\nPlot saved successfully as '{output_filepath}'")
    plt.show()

if __name__ == "__main__":
    generate_grouped_bar_chart()
