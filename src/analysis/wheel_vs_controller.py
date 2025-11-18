"""
This section contains functions that explore the data and provide insights.
"""

import pandas as pd
from scipy.stats import ttest_ind, mannwhitneyu





def get_wheel_perc_by_decile(setup_df):
    """
    Get the percentage of wheel users in each decile for each track. subtract the overall percentage of wheel users for each track.
    """
    # assign deciles to each group
    setup_df['decile'] = setup_df.groupby('track')['lap_time'].transform(
        lambda x: pd.qcut(
            x, 
            q=10, 
            labels=False, 
            duplicates='drop'
        )
    )


    # get the percentage of wheel users and controller users in each decile for each track
    wheel_perc = (
        setup_df
        .groupby(['track', 'decile'])['steering']
        .value_counts(normalize=True)
        .reset_index()
    )

    # keep only wheel user percentage and pivot on decile
    wheel_perc = (
        wheel_perc[wheel_perc['steering'] == 'Wheel']
        .drop(columns=['steering'])
        .pivot(index='track', columns='decile', values='proportion')
        # remove the multiple index
    )

    # get the percentage of wheel users in each track overall
    wheel_perc_overall = (
        setup_df
        .groupby('track')['steering']
        .value_counts(normalize=True)
        .reset_index()
    )

    # filter for wheel users remove steering column
    wheel_perc_overall = (
        wheel_perc_overall[wheel_perc_overall['steering'] == 'Wheel']
        .drop(columns=['steering'])
        .set_index('track')
    )['proportion']

    # subtract from each row in wheel_perc the corresponding value in wheel_perc_overall
    wheel_perc = wheel_perc.sub(wheel_perc_overall, axis=0)

    # plot a line graph of the percentage of wheel users in each decile for each track
    wheel_perc = (
        wheel_perc
        .reset_index()
        .melt(id_vars=['track'], var_name='decile', value_name='proportion')
    )

    return wheel_perc












def perform_statistical_tests(setup_df):
    """
    Performs the statistical tests (t and mw) and returns a dataframe with the results.
    """
    # This is the list that will hold our results
    results_list = []

    # Loop through each unique track
    for track in setup_df['track'].unique():
        
        # Filter for the current track
        track_df = setup_df[setup_df['track'] == track]
        
        # 1. Create the two groups, dropping any NaN lap times
        wheel_laptimes = track_df.loc[
            track_df['steering'] == 'Wheel', 'lap_time'
        ].dropna()
        
        controller_laptimes = track_df.loc[
            track_df['steering'] == 'Controller', 'lap_time'
        ].dropna()
        
        # 2. Skip track if we don't have enough data for a comparison
        if wheel_laptimes.empty or controller_laptimes.empty:
            print(f"Skipping {track}: not enough data for both groups.")
            continue

        # 3. Perform the T-test
        #    alternative='less' tests if the mean of group 1 (Wheel) is
        #    less than the mean of group 2 (Controller).
        t_stat, t_pvalue = ttest_ind(
            wheel_laptimes, 
            controller_laptimes, 
            alternative='less'
        )
        
        # 4. Perform the Mann-Whitney U test
        #    This is the more robust test for non-normal data (like laptimes)
        mw_stat, mw_pvalue = mannwhitneyu(
            wheel_laptimes, 
            controller_laptimes, 
            alternative='less'
        )
        
        # 5. Store the results
        results_list.append({
            'track': track,
            'avg_wheel_time': wheel_laptimes.mean(),
            'avg_controller_time': controller_laptimes.mean(),
            't_statistic': t_stat,
            't_pvalue': t_pvalue,
            'mw_statistic': mw_stat,
            'mw_pvalue': mw_pvalue
        })

    # Finally, convert your list of results into a DataFrame
    results_df = pd.DataFrame(results_list)

    results_df['t_conclusion'] = results_df['t_pvalue'] < 0.05
    results_df['mw_conclusion'] = results_df['mw_pvalue'] < 0.05
    # both tests agree
    results_df['both_agree'] = ((results_df['t_conclusion'] & results_df['mw_conclusion']) | 
            (~results_df['t_conclusion'] & ~results_df['mw_conclusion']) 
    )

    return results_df