import pandas as pd

def get_setup_vector(setup_df):
    setup_cols =  [
        'front_wing',
        'rear_wing',
        'diff_on_throttle',
        'diff_off_throttle',
        'engine_braking',
        'front_camber',
        'rear_camber',
        'front_toe',
        'rear_toe',
        'front_suspension',
        'rear_suspension',
        'front_anti_roll_bar',
        'rear_anti_roll_bar',
        'front_ride_height',
        'rear_ride_height',
        'brake_pressure',
        'front_brake_bias',
        'tyre_pressure_fr',
        'tyre_pressure_fl',
        'tyre_pressure_rr',
        'tyre_pressure_rl',
    ]

    return setup_df[setup_cols]