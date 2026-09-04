import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Create plots directory if it doesn't exist
plots_dir = 'plots'
if not os.path.exists(plots_dir):
    os.makedirs(plots_dir)
    print(f"Created directory: {plots_dir}")

# Load the data
df = pd.read_csv('results.csv')

# Clean the data - Remove any empty rows or summary rows at the end
df = df.dropna(subset=['Program'])
df = df[df['Program'].apply(lambda x: isinstance(x, str) and '.' in x)]

# Process the data
df['Program_Type'] = df['Program'].apply(lambda x: x.split('.')[0])  # Extract program type without extension
df['Is_Default'] = (df['Nice Value'] == 0)
df['Nice_Value_Type'] = df['Nice Value'].apply(lambda x: 'Default (0)' if x == 0 else 'Modified')

# Display data for debugging
print(f"Total rows in dataset: {len(df)}")
print(f"Program types: {df['Program_Type'].unique()}")
print(f"Nice values in dataset: {df['Nice Value'].unique()}")

# Group data for analysis
program_type_summary = df.groupby(['Program_Type', 'Nice_Value_Type'])['Turnaround Time (sec)'].agg(['mean', 'std']).reset_index()
nice_value_summary = df.groupby(['Nice Value'])['Turnaround Time (sec)'].agg(['mean', 'count']).reset_index()

# Calculate performance difference ratio (Modified/Default)
performance_comparison = pd.DataFrame()
for program_type in df['Program_Type'].unique():
    program_data = df[df['Program_Type'] == program_type]
    
    # Group by Input Size to pair modified with default
    for input_size in program_data['Input Size'].unique():
        pair = program_data[program_data['Input Size'] == input_size].sort_values('Is_Default')
        
        if len(pair) == 2:  # Ensure we have both modified and default
            # More robust filtering and checking
            modified_rows = pair[pair['Nice Value'] != 0]
            default_rows = pair[pair['Nice Value'] == 0]
            
            if len(modified_rows) > 0 and len(default_rows) > 0:
                modified = modified_rows.iloc[0]
                default = default_rows.iloc[0]
                
                row = {
                    'Program_Type': program_type,
                    'Input_Size': input_size,
                    'Nice_Value': modified['Nice Value'],
                    'Modified_TAT': modified['Turnaround Time (sec)'],
                    'Default_TAT': default['Turnaround Time (sec)'],
                    'Difference': modified['Turnaround Time (sec)'] - default['Turnaround Time (sec)'],
                    'Ratio': modified['Turnaround Time (sec)'] / default['Turnaround Time (sec)'] if default['Turnaround Time (sec)'] > 0 else float('inf'),
                    'Percentage_Change': ((modified['Turnaround Time (sec)'] - default['Turnaround Time (sec)']) / default['Turnaround Time (sec)']) * 100
                }
                performance_comparison = pd.concat([performance_comparison, pd.DataFrame([row])], ignore_index=True)

print(f"Created {len(performance_comparison)} comparison pairs")

# If we don't have any valid comparisons, exit gracefully
if len(performance_comparison) == 0:
    print("No valid modified/default pairs found for comparison. Please check your data.")
    exit(0)

# Create visualizations with error handling
try:
    # 1. Overview of TAT by Program Type and Nice Value Type
    plt.figure(figsize=(10, 6))
    sns.barplot(x='Program_Type', y='mean', hue='Nice_Value_Type', data=program_type_summary)
    plt.title('Average Turnaround Time by Program Type')
    plt.ylabel('Average TAT (seconds)')
    plt.xlabel('Program Type')
    plt.tight_layout()
    plt.savefig(f'{plots_dir}/avg_tat_by_program.png', dpi=300)
    plt.close()
    print("Created average TAT plot")

    # 2. Performance ratio comparison
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='Program_Type', y='Ratio', data=performance_comparison)
    plt.axhline(y=1, color='r', linestyle='--')
    plt.title('Modified/Default TAT Ratio by Program Type')
    plt.ylabel('Modified TAT / Default TAT (< 1 is better)')
    plt.tight_layout()
    plt.savefig(f'{plots_dir}/performance_ratio.png', dpi=300)
    plt.close()
    print("Created performance ratio plot")

    # 3. Nice value impact on TAT
    plt.figure(figsize=(10, 6))
    nice_value_plot = sns.scatterplot(
        x='Nice Value', 
        y='mean', 
        size='count',
        data=nice_value_summary,
        sizes=(50, 200)
    )
    plt.axvline(x=0, color='r', linestyle='--')
    plt.title('Impact of Nice Value on Average TAT')
    plt.ylabel('Average TAT (seconds)')
    plt.xlabel('Nice Value')
    plt.tight_layout()
    plt.savefig(f'{plots_dir}/nice_value_impact.png', dpi=300)
    plt.close()
    print("Created nice value impact plot")

    # 4. Percentage change from default by program type and nice value
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        x='Nice_Value', 
        y='Percentage_Change', 
        hue='Program_Type',
        style='Program_Type',
        s=100,
        data=performance_comparison
    )
    plt.axhline(y=0, color='r', linestyle='--')
    plt.title('Percentage Change from Default TAT')
    plt.ylabel('% Change (Negative is better)')
    plt.xlabel('Nice Value')
    plt.tight_layout()
    plt.savefig(f'{plots_dir}/percentage_change.png', dpi=300)
    plt.close()
    print("Created percentage change plot")

    # 5. Distribution of TAT by Program Type
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='Program_Type', y='Turnaround Time (sec)', hue='Nice_Value_Type', data=df)
    plt.title('Distribution of TAT by Program Type')
    plt.ylabel('TAT (seconds)')
    plt.tight_layout()
    plt.savefig(f'{plots_dir}/tat_distribution.png', dpi=300)
    plt.close()
    print("Created TAT distribution plot")

    # 6. Program performance by input size
    plt.figure(figsize=(12, 8))
    program_colors = {p: c for p, c in zip(df['Program_Type'].unique(), 
                                         plt.cm.tab10.colors[:len(df['Program_Type'].unique())])}
    
    for program in df['Program_Type'].unique():
        program_data = df[df['Program_Type'] == program]
        default_data = program_data[program_data['Nice Value'] == 0]
        modified_data = program_data[program_data['Nice Value'] != 0]
        
        if len(default_data) > 0:
            plt.scatter(default_data['Input Size'], default_data['Turnaround Time (sec)'], 
                      color=program_colors[program], marker='o', label=f"{program} (Default)")
        
        if len(modified_data) > 0:
            plt.scatter(modified_data['Input Size'], modified_data['Turnaround Time (sec)'], 
                      color=program_colors[program], marker='x', label=f"{program} (Modified)")
    
    plt.title('TAT vs Input Size by Program')
    plt.ylabel('TAT (seconds)')
    plt.xlabel('Input Size')
    plt.xscale('log')  # Log scale for better visualization of input size range
    plt.legend(loc='best')
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(f'{plots_dir}/input_size_impact.png', dpi=300)
    plt.close()
    print("Created input size impact plot")

    # 7. Create a more detailed nice value effectiveness plot
    if len(performance_comparison) > 0:
        plt.figure(figsize=(12, 8))
        for program in performance_comparison['Program_Type'].unique():
            program_comparison = performance_comparison[performance_comparison['Program_Type'] == program]
            if not program_comparison.empty:
                sns.lineplot(
                    x='Nice_Value', 
                    y='Percentage_Change',
                    data=program_comparison,
                    marker='o',
                    label=program
                )
        plt.axhline(y=0, color='r', linestyle='--')
        plt.title('Effect of Nice Value on Performance by Program Type')
        plt.ylabel('% Change from Default (Negative is better)')
        plt.xlabel('Nice Value')
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()
        plt.savefig(f'{plots_dir}/nice_value_by_program.png', dpi=300)
        plt.close()
        print("Created nice value by program plot")

    # 8. Heatmap of nice values versus program types
    # Create a pivot table for the heatmap if we have enough data
    if len(performance_comparison['Program_Type'].unique()) > 1 and len(performance_comparison['Nice_Value'].unique()) > 1:
        try:
            heatmap_data = performance_comparison.pivot_table(
                index='Program_Type',
                columns='Nice_Value',
                values='Percentage_Change',
                aggfunc='mean'
            )
            
            plt.figure(figsize=(12, 8))
            sns.heatmap(heatmap_data, cmap='RdYlGn_r', center=0, annot=True, fmt=".1f")
            plt.title('Nice Value Effect by Program Type (% Change)')
            plt.ylabel('Program Type')
            plt.xlabel('Nice Value')
            plt.tight_layout()
            plt.savefig(f'{plots_dir}/nice_value_heatmap.png', dpi=300)
            plt.close()
            print("Created nice value heatmap")
        except Exception as e:
            print(f"Skipping heatmap due to insufficient data: {e}")

    # 9. Create summary figure
    plt.figure(figsize=(16, 12))

    # Top left: Average TAT
    plt.subplot(2, 2, 1)
    sns.barplot(x='Program_Type', y='mean', hue='Nice_Value_Type', data=program_type_summary)
    plt.title('Average Turnaround Time by Program Type')
    plt.ylabel('Average TAT (seconds)')
    plt.xlabel('Program Type')

    # Top right: Ratio comparison
    plt.subplot(2, 2, 2)
    sns.boxplot(x='Program_Type', y='Ratio', data=performance_comparison)
    plt.axhline(y=1, color='r', linestyle='--')
    plt.title('Modified/Default TAT Ratio by Program Type')
    plt.ylabel('Modified TAT / Default TAT (< 1 is better)')

    # Bottom left: Nice value impact
    plt.subplot(2, 2, 3)
    nice_value_plot = sns.scatterplot(
        x='Nice Value', 
        y='mean', 
        size='count',
        data=nice_value_summary,
        sizes=(50, 200)
    )
    plt.axvline(x=0, color='r', linestyle='--')
    plt.title('Impact of Nice Value on Average TAT')
    plt.ylabel('Average TAT (seconds)')
    plt.xlabel('Nice Value')

    # Bottom right: Percentage change
    plt.subplot(2, 2, 4)
    sns.scatterplot(
        x='Nice_Value', 
        y='Percentage_Change', 
        hue='Program_Type',
        style='Program_Type',
        s=100,
        data=performance_comparison
    )
    plt.axhline(y=0, color='r', linestyle='--')
    plt.title('Percentage Change from Default TAT')
    plt.ylabel('% Change (Negative is better)')
    plt.xlabel('Nice Value')

    plt.tight_layout()
    plt.savefig(f'{plots_dir}/summary_analysis.png', dpi=300)
    plt.close()
    print("Created summary analysis plot")

except Exception as e:
    print(f"Error during plot creation: {e}")

# Generate summary statistics table
print("\n=== PERFORMANCE ANALYSIS SUMMARY ===\n")

# Overall summary
print("Overall TAT Comparison:")
overall_summary = df.groupby('Nice_Value_Type')['Turnaround Time (sec)'].agg(['mean', 'std', 'min', 'max']).round(4)
print(overall_summary)
print("\n")

# Program-wise summary
print("Program Type Performance:")
program_summary = df.pivot_table(
    index='Program_Type',
    columns='Nice_Value_Type',
    values='Turnaround Time (sec)',
    aggfunc='mean'
).round(4)
program_summary['Difference'] = (program_summary['Modified'] - program_summary['Default (0)']).round(4)
program_summary['Percent_Change'] = ((program_summary['Modified'] - program_summary['Default (0)']) / program_summary['Default (0)'] * 100).round(2)
print(program_summary)
print("\n")

# Nice value effectiveness
try:
    print("Effect of Nice Value Range:")
    nice_value_ranges = pd.cut(df[df['Nice Value'] != 0]['Nice Value'], 
                             bins=[-20, -10, 0, 10, 20], 
                             labels=['Very High Priority', 'High Priority', 'Low Priority', 'Very Low Priority'])
    nice_value_effect = df[df['Nice Value'] != 0].copy()
    nice_value_effect['Priority_Range'] = nice_value_ranges
    nice_range_summary = nice_value_effect.groupby('Priority_Range')['Turnaround Time (sec)'].agg(['mean', 'count']).round(4)
    print(nice_range_summary)
    print("\n")
except Exception as e:
    print(f"Couldn't analyze nice value ranges: {e}")

# Individual nice value performance
if len(performance_comparison) > 0:
    print("Top 5 Nice Values by Performance:")
    nice_value_performance = performance_comparison.groupby('Nice_Value')[['Ratio', 'Percentage_Change']].mean().sort_values('Ratio')
    print(nice_value_performance.head(5))
    print("\n")

# Save the processed data for further analysis if needed
performance_comparison.to_csv(f'{plots_dir}/nice_value_performance_comparison.csv', index=False)
tat_default = [2.256, 2.641, 4.233, 1.678]     # For processes 1 to 4 with default nice
tat_modified = [2.014, 2.578, 4.211, 1.574]   # For processes 1 to 4 with modified nice

# Create a dataframe for plotting
data = {
    "Process": ['bub.c', 'fac.c', 'mat.c', 'hs.c'] * 2,
    "Nice Type": ["Default"] * 4 + ["Modified"] * 4,
    "Turnaround Time": tat_default + tat_modified
}

df = pd.DataFrame(data)

# Plot with seaborn
plt.figure(figsize=(8, 5))
sns.set(style="whitegrid")

ax = sns.barplot(x="Process", y="Turnaround Time", hue="Nice Type", data=df,
                 palette=["#1f77b4", "#ff7f0e"])  # blue, orange

# Add value labels on bars
for p in ax.patches:
    ax.annotate(f'{p.get_height():.2f}', 
                (p.get_x() + p.get_width() / 2., p.get_height()), 
                ha='center', va='bottom', fontsize=10)

plt.title("Turnaround Time per Process (Default vs Modified Nice Values)")
plt.ylabel("Turnaround Time (sec)")
plt.xlabel("Process")
plt.legend(title="Nice Value")

plt.tight_layout()
plt.savefig(f'{plots_dir}/avg_tat_by_program.png', dpi=300)
plt.show()

print(f"Analysis complete. All visualizations saved to the '{plots_dir}/' directory")