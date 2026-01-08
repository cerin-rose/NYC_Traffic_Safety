import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def generate_eda_visuals(input_path, output_dir='reports/figures/'):
    df = pd.read_parquet(input_path)
    os.makedirs(output_dir, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="muted")
    
    # --- LAYER 1: SIMPLE & INTUITIVE (Layman) ---
    
    # 1. Total Crashes by Borough
    plt.figure(figsize=(10, 6))
    borough_counts = df['borough'].value_counts()
    sns.barplot(x=borough_counts.index, y=borough_counts.values)
    plt.title('Crash Volume by Borough (Total Count)', fontsize=15)
    plt.ylabel('Number of Reported Crashes')
    plt.savefig(f'{output_dir}01_borough_volume.png')
    plt.close()

    # 2. Hourly Trend (When do crashes happen?)
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=df.groupby('hour').size(), marker='o', color='red')
    plt.title('Daily Crash Patterns: Hourly Frequency', fontsize=15)
    plt.xlabel('Hour of Day (24h)')
    plt.ylabel('Average Crash Count')
    plt.savefig(f'{output_dir}02_hourly_trend.png')
    plt.close()

    # --- LAYER 2: ADVANCED & ANALYTICAL (Spatio-Temporal/Expert) ---

    # 3. Severity Distribution (Injury vs Death Concentration)
    plt.figure(figsize=(10, 6))
    severity_by_borough = df.groupby('borough')['severity_score'].mean().sort_values(ascending=False)
    sns.barplot(x=severity_by_borough.index, y=severity_by_borough.values, palette='Reds_r')
    plt.title('Risk Inequality: Average Severity Score by Borough', fontsize=15)
    plt.ylabel('Avg Severity (Weighted Deaths/Injuries)')
    plt.savefig(f'{output_dir}03_severity_inequality.png')
    plt.close()

    # 4. Spatio-Temporal Heatmap (Hour vs Day of Week)
    plt.figure(figsize=(12, 8))
    pivot = df.pivot_table(index='day_of_week', columns='hour', values='severity_score', aggfunc='mean')
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    pivot = pivot.reindex(days)
    sns.heatmap(pivot, cmap='YlOrRd', annot=False)
    plt.title('Expert View: Severity Intensity Matrix (Space-Time Interaction)', fontsize=15)
    plt.savefig(f'{output_dir}04_severity_heatmap.png')
    plt.close()

    print(f"Visualizations generated and saved in {output_dir}")

if __name__ == "__main__":
    generate_eda_visuals('data/processed/collisions_cleaned.parquet')
