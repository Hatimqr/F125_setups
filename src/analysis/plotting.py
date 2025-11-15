import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import altair as alt


def plot_lap_time_distributions(setup_df):
    """
    Plots the distribution of lap times for all tracks in a grid of histograms.
    """
    # check distribution of lap times for all tracks in a grid of histograms
    # Create a grid of histograms: one for each track
    tracks = setup_df['track'].unique()
    n_tracks = len(tracks)
    n_cols = 4
    n_rows = int(np.ceil(n_tracks / n_cols))

    fig, axes = plt.subplots(n_rows, n_cols, figsize=(4*n_cols, 3*n_rows), sharex=False, sharey=False)
    axes = axes.flatten()

    for i, track in enumerate(tracks):
        ax = axes[i]
        sns.histplot(
            data=setup_df[setup_df['track'] == track], 
            x='lap_time', 
            hue='steering', 
            multiple='stack', 
            ax=ax,
            bins=30,
            kde=False
        )
        ax.set_title(track)
        ax.set_xlabel("Lap Time")
        ax.set_ylabel("Count")

    # Hide any empty subplots
    for j in range(i+1, len(axes)):
        axes[j].axis('off')

    plt.tight_layout()

    plt.show()






def create_effect_size_plot(df, track_col, r_b_col, p_val_col):
    """
    Generates an effect size dot plot using Rank-Biserial Correlation (r_b).
    
    Args:
        df (pd.DataFrame): Your results DataFrame (must include r_b values).
        track_col (str): The column name for track names (e.g., 'track').
        r_b_col (str): The column name for the Rank-Biserial Correlation (e.g., 'r_b').
        p_val_col (str): The column name for the p-value (e.g., 'mw_pvalue').
        
    Returns:
        alt.Chart: An Altair chart object. Displays automatically in notebooks.
    """
    
    # 1. Create the base chart
    base = alt.Chart(df).properties(
        title='Effect Size: Wheel vs. Controller (Wheel < 0 < Controller)'
    )

    # 2. Create the vertical line at x=0 (the "No Effect" line)
    rule = alt.Chart(pd.DataFrame({'x': [0]})).mark_rule(color='black', strokeDash=[3,3]).encode(
        x='x',
        size=alt.value(1)
    )

    # 3. Create the "dots" (points) for each track
    points = base.mark_point(filled=True, size=100).encode(
        # X-axis: The effect size and direction (using r_b_col)
        x=alt.X(r_b_col, 
                title='Effect Size (Rank-Biserial Correlation)',
                scale=alt.Scale(zero=False),
                axis=alt.Axis(grid=False)),
        
        # Y-axis: The track, sorted by the r_b_col
        y=alt.Y(track_col, 
                title='Track',
                sort=alt.SortField(field=r_b_col, order="ascending")),
        
        # Color: Conditionally set color based on the p-value
        color=alt.condition(
            alt.datum[p_val_col] < 0.05,  # The significance test
            alt.value('#1f77b4'),        # Color if True (Significant)
            alt.value('#d62728')         # Color if False (Not Significant)
        ),
        
        # Tooltip to show all data on hover
        tooltip=[
            alt.Tooltip(track_col),
            alt.Tooltip(r_b_col, format='.3f', title='Rank-Biserial r'),
            alt.Tooltip(p_val_col, format='.4f', title='P-Value')
        ]
    ).interactive() # Make it zoomable and pannable

    # 4. Add a dummy legend (since conditional color doesn't make one)
    legend_data = pd.DataFrame({
        'is_significant': [True, False],
        'label': ['Significant (p < 0.05)', 'Not Significant (p >= 0.05)']
    })
    
    legend = alt.Chart(legend_data).mark_point().encode(
        y=alt.Y('label', axis=None), # Hide axis
        color=alt.Color('is_significant', 
                        legend=alt.Legend(title="Result"),
                        scale=alt.Scale(domain=[True, False], 
                                        range=['#1f77b4', '#d62728']))
    )

    # 5. Combine the points, line, and legend
    chart = (rule + points) | legend
    
    return chart