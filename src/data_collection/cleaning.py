import pandas as pd

def convert_time_to_seconds(time_str):
    if pd.isna(time_str):
        return None
    parts = time_str.split(':')
    if len(parts) == 2:
        minutes = float(parts[0])
        seconds = float(parts[1])
        return (minutes * 60) + seconds
    return None # Handle other cases if necessary



def remove_degree(angle_str):
    if pd.isna(angle_str):
        return None
    angle_str = angle_str.replace('˚', '')
    return float(angle_str)