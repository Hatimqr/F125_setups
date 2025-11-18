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

    # 1. Create the base chart (without background)
    base = alt.Chart(df)

    # 2. Create the vertical line at x=0 (the "No Effect" line)
    rule = alt.Chart(pd.DataFrame({'x': [0]})).mark_rule(color='#cccccc', strokeDash=[3,3]).encode(
        x='x',
        size=alt.value(1)
    )

    # 3. Create the "dots" (points) for each track
    points = base.mark_point(filled=True, size=100).encode(
        # X-axis: The effect size and direction (using r_b_col)
        x=alt.X(r_b_col,
                title='Effect Size (Rank-Biserial Correlation)',
                scale=alt.Scale(zero=False),
                axis=alt.Axis(grid=False, labelColor='#ffffff', titleColor='#ffffff')),

        # Y-axis: The track, sorted by the r_b_col
        y=alt.Y(track_col,
                title='Track',
                sort=alt.SortField(field=r_b_col, order="ascending"),
                axis=alt.Axis(labelColor='#ffffff', titleColor='#ffffff')),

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

    # 5. Combine the points and line
    combined = rule + points

    # 6. Add legend and properties
    chart = (combined | legend).properties(
        title='Effect Size: Wheel vs. Controller (Wheel < 0 < Controller)',
        background='#1a1a1a'
    )

    return chart.configure_title(
        color='#ffffff'
    ).configure_legend(
        titleColor='#ffffff',
        labelColor='#ffffff'
    )

















def plot_laptime_histograms(df, cols=4):
    """
    Plot a grid of histograms for laptimes by track with elite laps highlighted using Altair.

    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with columns 'track', 'lap_time', and 'is_elite'
    cols : int, default=4
        Number of columns in the grid

    Returns:
    --------
    alt.Chart
        Altair chart object
    """
    tracks = sorted(df['track'].unique())

    # Create a chart for each track
    charts = []

    for track in tracks:
        track_data = df[df['track'] == track].copy()

        # Base histogram for non-elite laps
        non_elite_base = alt.Chart(track_data[~track_data['is_elite']]).encode(
            x=alt.X('lap_time:Q', bin=alt.Bin(maxbins=40), title='Lap Time (s)'),
            y='count()',
        ).mark_bar(color='#1f77b4', opacity=0.8)

        # Histogram for elite laps
        elite_base = alt.Chart(track_data[track_data['is_elite']]).encode(
            x=alt.X('lap_time:Q', bin=alt.Bin(maxbins=10)),
            y='count()',
        ).mark_bar(color='#ff1744', opacity=0.8)

        # Combine histograms
        histogram = alt.layer(non_elite_base, elite_base).resolve_scale(y='independent')

        # Add a vertical line at the elite threshold (max of elite laps = worst elite lap)
        elite_threshold = track_data[track_data['is_elite']]['lap_time'].max()
        threshold_data = pd.DataFrame({
            'threshold': [elite_threshold],
            'label': [f'Elite threshold: {elite_threshold:.2f}s']
        })

        threshold_line = alt.Chart(threshold_data).mark_rule(
            color='#ffeb3b', strokeDash=[5, 5], size=2
        ).encode(
            x='threshold:Q',
            tooltip='label:N'
        )

        # Combine histogram and threshold line
        chart = alt.layer(histogram, threshold_line).properties(
            width=300,
            height=250,
            title=f"{track.capitalize()} (n={len(track_data)})"
        ).encode(
            x=alt.X('lap_time:Q', scale=alt.Scale(domain=[track_data['lap_time'].min() - 1, track_data['lap_time'].max() + 1]))
        )

        charts.append(chart)

    # Arrange in grid
    grid = alt.vconcat(*[
        alt.hconcat(*charts[i:i+cols])
        for i in range(0, len(charts), cols)
    ])

    # Apply configuration to the grid (including background)
    return grid.properties(
        background='#1a1a1a'
    ).configure_title(
        color='#ffffff'
    ).configure_axis(
        labelColor='#ffffff',
        titleColor='#ffffff',
        gridColor='#333333'
    ).configure_legend(
        titleColor='#ffffff',
        labelColor='#ffffff'
    )





def plot_pca_scatter(df, shade=False):
    """
    Plot PC1 vs PC2 scatter plot using Altair.
    
    Parameters:
    -----------
    df : pd.DataFrame
        DataFrame with columns 'PC1', 'PC2', 'lap_time', and 'is_elite'
    shade : bool, default=False
        If False: color by elite status (bright green=elite, deep blue=non-elite)
        If True: color by lap time gradient (red=slow, green=fast)
    
    Returns:
    --------
    alt.Chart
        Altair scatter plot
    """
    if shade:
        # Gradient coloring by lap time (red-green)
        chart = alt.Chart(df).mark_circle(opacity=0.85, size=120).encode(
            x=alt.X('PC1:Q', title='PC1'),
            y=alt.Y('PC2:Q', title='PC2'),
            color=alt.Color('lap_time:Q', 
                           scale=alt.Scale(scheme='redyellowgreen', reverse=True),
                           title='Lap Time (s)'),
            tooltip=[
                alt.Tooltip('lap_time:Q', format='.2f', title='Lap Time'),
                alt.Tooltip('is_elite:N', title='Elite')
            ]
        ).properties(
            width=600,
            height=600,
            title='PCA: PC1 vs PC2 (shaded by lap time)',
            background='#1a1a1a'
        ).configure_title(
            color='#ffffff'
        ).configure_axis(
            labelColor='#ffffff',
            titleColor='#ffffff',
            gridColor='#333333'
        ).configure_legend(
            titleColor='#ffffff',
            labelColor='#ffffff'
        )
    else:
        # Categorical coloring by elite status - vibrant colors
        chart = alt.Chart(df).mark_circle(opacity=0.85, size=120).encode(
            x=alt.X('PC1:Q', title='PC1'),
            y=alt.Y('PC2:Q', title='PC2'),
            color=alt.Color('is_elite:N',
                           scale=alt.Scale(domain=[False, True], 
                                          range=['#1f77b4', '#ff1744']),
                           title='Elite Lap'),
            tooltip=[
                alt.Tooltip('lap_time:Q', format='.2f', title='Lap Time'),
                alt.Tooltip('is_elite:N', title='Elite')
            ]
        ).properties(
            width=600,
            height=600,
            title='PCA: PC1 vs PC2 (colored by elite status)',
            background='#1a1a1a'
        ).configure_title(
            color='#ffffff'
        ).configure_axis(
            labelColor='#ffffff',
            titleColor='#ffffff',
            gridColor='#333333'
        ).configure_legend(
            titleColor='#ffffff',
            labelColor='#ffffff'
        )
    
    return chart