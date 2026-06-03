import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks, peak_widths
import pathlib

# ==============================================================================
# --- 1. USER CONFIGURATION AREA ---
# ==============================================================================

# Set the main directory where all your simulation folders are located.
MAIN_DIRECTORY = r'\BEST4F\Task_SALT\Saltwater'

# --- Column Definitions for Different Simulation Types ---
COLUMN_CONFIG = {
    "CAP-G8-DEG": {
        "analysis_cols": {':CAP': 1, ':G8': 3, ':DEG': 5, ':WAT': 7, ':CAP-G8-DEG': 11},
        "plot_cols": [(1, 'CAP'), (3, 'G8'), (5, 'DEG'), (7, 'WAT'), (9, 'GAS'), (11, 'CAP,G8,DEG')]
    },
    "SBT-G8-CHT": {
        "analysis_cols": {':SBT': 1, ':G8': 3, ':CHT': 5, ':WAT': 7, ':SBT-G8-CHT': 11},
        "plot_cols": [(1, 'SBT'), (3, 'G8'), (5, 'CHT'), (7, 'WAT'), (9, 'GAS'), (11, 'SBT,G8,CHT')]
    },
    "SBT-L42-G8-CHT": {
        "analysis_cols": {':SBT': 1, ':L42': 3, ':G8': 5, ':CHT': 7, ':WAT': 9, ':SBT-L42-G8-CHT': 13},
        "plot_cols": [(1, 'SBT'), (3, 'L42'), (5, 'G8'), (7, 'CHT'), (9, 'WAT'), (11, 'GAS'), (13, 'SBT,L42,G8,CHT')]
    },
    "CBT-BDO-DEG": {
        "analysis_cols": {':CBT': 1, ':BDO': 3, ':DEG': 5, ':WAT': 7, ':CBT-BDO-DEG': 11},
        "plot_cols": [(1, 'CBT'), (3, 'BDO'), (5, 'DEG'), (7, 'WAT'), (9, 'GAS'), (11, 'CBT,BDO,DEG')]
    },
    "CBT-BDO-DEG-L42": {
        "analysis_cols": {':CBT': 1, ':BDO': 3, ':DEG': 5, ':L42': 7, ':WAT': 9, ':CBT-BDO-DEG-L42': 13},
        "plot_cols": [(1, 'CBT'), (3, 'BDO'), (5, 'DEG'), (7, 'L42'), (9, 'WAT'), (11, 'GAS'), (13, 'CBT,BDO,DEG,L42')]
    },
    "11n-G8-DEG": {
        "analysis_cols": {':11n': 1, ':G8': 3, ':DEG': 5, ':WAT': 7, ':11n-G8-DEG': 11},
        "plot_cols": [(1, '11n'), (3, 'G8'), (5, 'DEG'), (7, 'WAT'), (9, 'GAS'), (11, '11n,G8,DEG')]
    }
}

# --- General Analysis and Plotting Settings ---
SMOOTHING_WINDOW = 5
PEAK_PROMINENCE = 0.1
PLOT_IMAGE_FORMAT = 'svg'

# --- Plot Naming & Labeling Conventions ---
# You can use the {filename} placeholder to dynamically inject the source file name.
CHART_TITLE_TEMPLATE = "{filename}" #"Density Profile for {filename}"
X_AXIS_TITLE = "Distribution along Z-axis (Å)"
Y_AXIS_TITLE_NORMALIZED = "Relative Density" #Relative to Water
Y_AXIS_TITLE_RAW = "Density"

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
LEGEND_NCOL = 3                           # Arrange legend horizontally in 3 columns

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
LINE_THICKNESS = 4.0  # Adjust this value to make the lines thicker or thinner

LINE_STYLES =  ['-', '-.', '--', ':', '-', '-.', '--']
COLOR_PALETTE = ['#4477AA', '#EE6677', '#228833', '#CCBB44', '#66CCEE', '#AA3377', '#BBBBBB']

# Apply base font parameters globally
plt.rcParams.update({
    'font.family': GLOBAL_FONT_FAMILY,
    'figure.dpi': 100,        
    'savefig.dpi': 300
})

# ==============================================================================
# --- 2. ANALYSIS AND PLOTTING FUNCTIONS ---
# ==============================================================================

def smooth_data(data, window_size):
    window = np.ones(int(window_size)) / int(window_size)
    return np.convolve(data, window, mode='same')

def calculate_fwhm(x_data, y_data, peak_indices):
    widths_in_indices, _, _, _ = peak_widths(y_data, peak_indices, rel_height=0.5)
    delta_x = np.mean(np.diff(x_data)) if len(x_data) > 1 else 1
    return widths_in_indices * delta_x

def analyze_density_data(file_path, data_array, config):
    all_column_results = []
    variable_name = file_path.parts[file_path.parts.index('Analysis') - 1]
    for col_name, col_idx in config["analysis_cols"].items():
        if col_idx >= data_array.shape[1]:
            continue
        try:
            x_data = data_array[:, 0]
            y_data = data_array[:, col_idx]
            smoothed_y = smooth_data(y_data, SMOOTHING_WINDOW)
            peaks_indices, _ = find_peaks(smoothed_y, prominence=PEAK_PROMINENCE)
            if len(peaks_indices) < 2:
                continue
            peak_heights = smoothed_y[peaks_indices]
            two_major_peaks_indices = peaks_indices[np.argsort(peak_heights)[-2:]]
            fwhms = calculate_fwhm(x_data, smoothed_y, two_major_peaks_indices)
            peak_info = sorted(zip(x_data[two_major_peaks_indices], smoothed_y[two_major_peaks_indices], fwhms), key=lambda item: item[0])
            peak1_x, peak1_y, peak1_fwhm = peak_info[0]
            peak2_x, peak2_y, peak2_fwhm = peak_info[1]
            results = {
                "variable_name": variable_name, "file_name": file_path.name, "column_analyzed": col_name,
                "peak1_x": peak1_x, "peak1_y": peak1_y, "peak1_fwhm": peak1_fwhm,
                "peak2_x": peak2_x, "peak2_y": peak2_y, "peak2_fwhm": peak2_fwhm,
                "smoothed_sum": np.sum(smoothed_y), "smoothed_max": np.max(smoothed_y)
            }
            all_column_results.append(results)
        except Exception as e:
            print(f"  - Error analyzing column '{col_name}' in {file_path.name}: {e}")
    return all_column_results

def plot_density_data(file_path, data_array, config, save_dir, is_normalized):
    """Generates a plot, expanding the y-axis to fit the legend in the upper right."""
    plot_cols_indices = [item[0] for item in config["plot_cols"]]
    plot_cols_labels = [item[1] for item in config["plot_cols"]]
    
    fig, ax = plt.subplots(figsize=(FIGURE_WIDTH, FIGURE_HEIGHT))
    x_values = data_array[:, 0]
    
    for i, col_idx in enumerate(plot_cols_indices):
        if col_idx >= data_array.shape[1]:
            print(f"  - Warning: Column '{plot_cols_labels[i]}' (index {col_idx}) is out of bounds for plotting. Skipping.")
            continue
        
        y_values = data_array[:, col_idx]
        
        style = LINE_STYLES[i % len(LINE_STYLES)]
        color = COLOR_PALETTE[i % len(COLOR_PALETTE)]
        
        ax.plot(x_values, y_values, label=plot_cols_labels[i], linestyle=style, color=color, linewidth=LINE_THICKNESS)
        
    title = CHART_TITLE_TEMPLATE.format(filename=file_path.stem)
    save_path = save_dir / f"{file_path.stem}.{PLOT_IMAGE_FORMAT}"
    
    ax.set_title(title, fontsize=CHART_TITLE_FONTSIZE, fontweight=CHART_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, pad=TITLE_PAD)
    ax.set_xlabel(X_AXIS_TITLE, fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
    
    y_label = Y_AXIS_TITLE_NORMALIZED if is_normalized else Y_AXIS_TITLE_RAW
    ax.set_ylabel(y_label, fontsize=AXIS_TITLE_FONTSIZE, fontweight=AXIS_TITLE_WEIGHT, family=GLOBAL_FONT_FAMILY, labelpad=LABEL_PAD)
    
    plt.setp(ax.get_xticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
    plt.setp(ax.get_yticklabels(), fontsize=TICK_LABEL_FONTSIZE, fontweight=TICK_LABEL_WEIGHT, family=GLOBAL_FONT_FAMILY)
    
    # --- MODIFICATION: Make the plot border (spines) bold ---
    for spine in ax.spines.values():
        spine.set_linewidth(AXIS_LINE_WIDTH)

    # --- MODIFICATION: Make the tick marks bold and longer ---
    ax.tick_params(axis='both', which='major', pad=TICK_PAD, width=TICK_MARK_WIDTH, length=TICK_MARK_LENGTH)
    
    ax.grid(False)
    
    current_ymin, current_ymax = ax.get_ylim()
    y_range = current_ymax - current_ymin
    ax.set_ylim(current_ymin, current_ymax + (y_range * 0.05)) 
    
    legend_prop = {'size': LEGEND_FONTSIZE, 'weight': LEGEND_WEIGHT, 'family': GLOBAL_FONT_FAMILY}
    ax.legend(loc=LEGEND_LOCATION, bbox_to_anchor=LEGEND_BBOX_TO_ANCHOR, 
              prop=legend_prop, frameon=LEGEND_FRAME_ON, ncol=LEGEND_NCOL)
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close(fig)

def get_config_for_path(file_path):
    path_str = str(file_path)
    sorted_configs = sorted(COLUMN_CONFIG.items(), key=lambda item: len(item[0].split('-')), reverse=True)
    
    for key, config_data in sorted_configs:
        components = key.split('-')
        if all(comp in path_str for comp in components):
            return config_data
    return None

def main():
    main_dir = pathlib.Path(MAIN_DIRECTORY)
    if not main_dir.is_dir():
        print(f"Error: Main directory not found at '{main_dir}'")
        return
    plots_output_dir = main_dir / "Density_Plots_060126"
    plots_output_dir.mkdir(exist_ok=True)
    analysis_output_path = main_dir / "Density_total_analysis_report.csv"
    print("Searching for '*.Density.dat' files...")
    dat_files = list(main_dir.glob('**/Analysis/Cpptraj*/*.Density.dat'))
    
    if not dat_files:
        print("No '*.Density.dat' files found.")
        return
    print(f"Found {len(dat_files)} files to process.")
    master_analysis_results = []
    
    for file_path in dat_files:
        print(f"\nProcessing file: {file_path.name}")
        config = get_config_for_path(file_path)
        
        if not config:
            print("  - Warning: No matching configuration found in COLUMN_CONFIG. Skipping.")
            continue
        
        try:
            data_array = pd.read_csv(file_path, sep=r'\s+', comment='#', header=None).to_numpy()
        except Exception as e:
            print(f"  - Error reading file: {e}. Skipping.")
            continue
        # --- AGNOSTIC NORMALIZATION LOGIC ---
        is_normalized = False
        
        # Check if the file should be excluded from normalization
        is_partial_charge = ".Partial.Charge.Density.dat" in file_path.name
        is_electron_density = ".Electron.Density.dat" in file_path.name
        
        if not (is_partial_charge or is_electron_density):
            wat_col_idx = config["analysis_cols"].get(':WAT')
            if wat_col_idx is not None and wat_col_idx < data_array.shape[1]:
                wat_y = data_array[:, wat_col_idx]
                smoothed_wat = smooth_data(wat_y, SMOOTHING_WINDOW)
                
                # Attempt to find the two major peaks for the true "average maximum"
                peaks_indices, _ = find_peaks(smoothed_wat, prominence=PEAK_PROMINENCE)
                if len(peaks_indices) >= 2:
                    top_two_peaks = np.sort(smoothed_wat[peaks_indices])[-2:]
                    norm_factor = np.mean(top_two_peaks)
                else:
                    # Fallback if water resembles a flat plateau instead of two peaks
                    threshold = np.percentile(smoothed_wat, 95)
                    norm_factor = np.mean(smoothed_wat[smoothed_wat >= threshold])
                
                if norm_factor > 0:
                    # Divide all columns (except index 0 which is X-axis distribution) by the normalization factor
                    data_array[:, 1:] = data_array[:, 1:] / norm_factor
                    is_normalized = True
                    print(f"  - Normalized all data values by average WAT max ({norm_factor:.4f})")
            else:
                print("  - Warning: ':WAT' column not found for normalization. Using raw data for analysis.")
        else:
            print("  - Excluded from normalization based on file type. Using raw data for analysis.")
        
        analysis_results = analyze_density_data(file_path, data_array, config)
        if analysis_results:
            master_analysis_results.extend(analysis_results)
            print(f"  - Analysis complete for {len(analysis_results)} columns.")
        
        # --- NEW: Only plot if the data was successfully normalized ---
        if is_normalized:
            plot_density_data(file_path, data_array, config, plots_output_dir, is_normalized)
            print(f"  - Plot saved to '{plots_output_dir.name}' directory.")
        else:
            print("  - Skipped plotting (file was not normalized).")
        
    if master_analysis_results:
        report_df = pd.DataFrame(master_analysis_results)
        report_df.to_csv(analysis_output_path, index=False)
        print(f"\nAnalysis report successfully saved to '{analysis_output_path}'")
    else:
        print("\nProcessing complete, but no data was successfully analyzed to create a report.")

if __name__ == "__main__":
    main()
