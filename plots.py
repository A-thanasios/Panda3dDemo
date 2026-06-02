import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
from pathlib import Path

# Set style
plt.style.use('default')

def generate_bar_plot():
    """Generate bar plot from CSV data and save as PNG"""
    df = pd.read_csv('data_bar.csv')
    
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white', edgecolor='none')
    
    x = np.arange(len(df['category']))
    width = 0.2
    
    ax.bar(x - 1.5*width, df['Q1'], width, label='Q1', color='#2E7D32')
    ax.bar(x - 0.5*width, df['Q2'], width, label='Q2', color='#1976D2')
    ax.bar(x + 0.5*width, df['Q3'], width, label='Q3', color='#F57C00')
    ax.bar(x + 1.5*width, df['Q4'], width, label='Q4', color='#C62828')
    
    ax.set_xlabel('Products', fontsize=12, fontweight='bold')
    ax.set_ylabel('Sales', fontsize=12, fontweight='bold')
    ax.set_title('Quarterly Sales by Product', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(df['category'])
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('plot_bar.png', dpi=100, facecolor='white')
    plt.close()
    print("✓ Generated plot_bar.png")

def generate_heatmap():
    """Generate heatmap from CSV data and save as PNG"""
    df = pd.read_csv('data_heatmap.csv')
    df.set_index('Location', inplace=True)
    
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white', edgecolor='none')
    
    im = ax.imshow(df.values, cmap='RdYlGn', aspect='auto')
    
    ax.set_xticks(np.arange(len(df.columns)))
    ax.set_yticks(np.arange(len(df.index)))
    ax.set_xticklabels(df.columns)
    ax.set_yticklabels(df.index)
    
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
    
    for i in range(len(df.index)):
        for j in range(len(df.columns)):
            text = ax.text(j, i, int(df.values[i, j]), ha="center", va="center", color="black", fontweight='bold')
    
    ax.set_title('Temperature Heatmap by Zone and Day', fontsize=14, fontweight='bold')
    fig.colorbar(im, ax=ax, label='Temperature (°C)')
    
    plt.tight_layout()
    plt.savefig('plot_heatmap.png', dpi=100, facecolor='white')
    plt.close()
    print("✓ Generated plot_heatmap.png")

def generate_boxplot():
    """Generate boxplot from CSV data and save as PNG"""
    df = pd.read_csv('data_boxplot.csv')
    
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white', edgecolor='none')
    
    groups = df['Group'].unique()
    data = [df[df['Group'] == group]['Value'].values for group in groups]
    
    bp = ax.boxplot(data, labels=groups, patch_artist=True)
    
    colors = ['#4CAF50', '#2196F3', '#FF9800']
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    
    ax.set_ylabel('Values', fontsize=12, fontweight='bold')
    ax.set_title('Distribution Comparison Across Groups', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('plot_boxplot.png', dpi=100, facecolor='white')
    plt.close()
    print("✓ Generated plot_boxplot.png")

if __name__ == '__main__':
    print("Generating plots from CSV data...")
    generate_bar_plot()
    generate_heatmap()
    generate_boxplot()
    print("Done! All plots generated.")