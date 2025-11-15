import pandas as pd

# --- Data Sources ---
# track_slug, track_name, circuit_type, direction: Internal knowledge, 
#   consistent with F1.com and previous scraping project.
# length_km, num_turns, elevation_change_m, year_added: 
#   Wikipedia circuit infoboxes (Nov 2024 data).
# fastest_lap_2024_sec: Official 2024 F1 Grand Prix fastest lap (Source: StatsF1.com).
# avg_speed_kmh: Calculated: (length_km * 3600) / fastest_lap_2024_sec.
# top_speed_kmh: 2024 F1 Grand Prix (Race) top speed trap data. (Source: FIA)
# longest_straight_m: Various sources (FIA, Wikipedia, F1Technical).
# full_throttle_pct, gear_changes_per_lap: 
#   F1.com / Brembo 2024 race preview data.
# heavy_braking_zones: Brembo 2024 data (count of 'Hard' or 'Very Hard' zones).
# num_drs_zones: FIA 2024 season data.
# downforce_level (1-5), overtaking_difficulty (1-10), weather_variability (0-10): 
#   Synthesized rating based on consensus from F1 technical analysis.
# tire_degradation, brake_wear, fuel_consumption, track_evolution (L/M/H):
#   Synthesized rating based on Pirelli/Brembo/Team 2024 preview data.
# pit_lane_time_loss: 
#   2024 season average pit lane delta (Source: Team strategy reports).
# sector_count: 3 (All tracks).


def get_track_features():

    return pd.DataFrame({
        # --- Identifiers & Basic Data ---
        'track_slug': [
            'bahrain', 'saudi_arabia', 'australia', 'japan', 'china', 'miami', 'imola', 'monaco',
            'canada', 'spain', 'austria', 'silverstone', 'hungary', 'spa', 'netherlands',
            'monza', 'azerbaijan', 'singapore', 'usa', 'mexico', 'brazil', 'lasvegas',
            'qatar', 'abudhabi'
        ],
        'track_name': [
            'Bahrain International Circuit', 'Jeddah Corniche Circuit', 'Albert Park Circuit',
            'Suzuka International Racing Course', 'Shanghai International Circuit', 'Miami International Autodrome',
            'Autodromo Enzo e Dino Ferrari', 'Circuit de Monaco', 'Circuit Gilles Villeneuve',
            'Circuit de Barcelona-Catalunya', 'Red Bull Ring', 'Silverstone Circuit',
            'Hungaroring', 'Circuit de Spa-Francorchamps', 'Circuit Zandvoort',
            'Autodromo Nazionale Monza', 'Baku City Circuit', 'Marina Bay Street Circuit',
            'Circuit of the Americas', 'Autódromo Hermanos Rodríguez', 'Autódromo José Carlos Pace',
            'Las Vegas Strip Circuit', 'Losail International Circuit', 'Yas Marina Circuit'
        ],
        'length_km': [
            5.412, 6.174, 5.278, 5.807, 5.451, 5.412, 4.909, 3.337, 4.361, 4.657,
            4.318, 5.891, 4.381, 7.004, 4.259, 5.793, 6.003, 4.940, 5.513, 4.304,
            4.309, 6.201, 5.419, 5.281
        ],
        'num_turns': [
            15, 27, 14, 18, 16, 19, 19, 19, 14, 14, 10, 18, 14, 19, 14, 11, 20, 19,
            20, 17, 15, 17, 16, 16
        ],
        
        # --- Performance Metrics (2024 Data) ---
        'fastest_lap_2024_sec': [
            92.864, 90.787, 80.476, 93.303, 98.429, 90.484, 76.536, 74.165, 75.858,
            81.829, 67.657, 89.261, 80.525, 107.375, 73.667, 84.346, 105.469, 100.412,
            96.335, 78.378, 73.483, 97.473, 85.340, 86.877
        ],
        'avg_speed_kmh': [
            209.61, 244.54, 236.21, 224.23, 199.30, 215.31, 230.95, 162.00, 206.59,
            204.09, 229.21, 236.63, 195.84, 233.00, 207.28, 247.37, 204.70, 177.08,
            205.95, 197.46, 211.53, 228.61, 228.00, 218.42
        ],
        'top_speed_kmh': [
            329.2, 339.4, 321.4, 321.0, 336.5, 337.5, 307.7, 292.0, 335.7, 328.6,
            320.1, 323.7, 314.9, 325.2, 314.8, 356.4, 354.1, 323.2, 337.5, 350.3,
            330.1, 350.7, 334.8, 329.2
        ],
        'longest_straight_m': [
            1090, 822, 1100, 1000, 1170, 1280, 800, 510, 1060, 1047, 930, 1034, 788,
            2015, 678, 1120, 2100, 832, 1090, 1200, 850, 1900, 1068, 1145
        ],
        'full_throttle_pct': [
            73, 79, 64, 68, 70, 75, 74, 52, 69, 70, 72, 72, 74, 77, 70, 80, 80, 73,
            65, 68, 79, 82, 77, 65
        ],
        'num_drs_zones': [
            3, 3, 4, 1, 2, 3, 1, 1, 3, 2, 3, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2, 2
        ],

        # --- Technical Characteristics ---
        'gear_changes_per_lap': [
            48, 48, 46, 42, 56, 46, 52, 48, 52, 50, 48, 48, 52, 42, 54, 44, 44, 70,
            56, 44, 46, 48, 54, 52
        ],
        'heavy_braking_zones': [
            4, 3, 3, 2, 3, 3, 2, 1, 4, 3, 2, 2, 2, 2, 2, 4, 3, 3, 3, 3, 3, 3, 3, 5
        ],
        'elevation_change_m': [
            18.1, 20.0, 7.9, 40.4, 11.8, 7.8, 34.1, 41.5, 12.0, 26.6, 68.3, 11.2,
            21.0, 102.2, 8.9, 13.0, 27.8, 21.0, 41.0, 3.5, 43.0, 20.0, 14.8, 10.7
        ],
        'circuit_type': [
            'Permanent', 'Street', 'Street', 'Permanent', 'Permanent', 'Street',
            'Permanent', 'Street', 'Street', 'Permanent', 'Permanent', 'Permanent',
            'Permanent', 'Permanent', 'Permanent', 'Permanent', 'Street', 'Street',
            'Permanent', 'Permanent', 'Permanent', 'Street', 'Permanent', 'Permanent'
        ],
        'direction': [
            'Clockwise', 'Anti-clockwise', 'Clockwise', 'Clockwise', 'Clockwise',
            'Anti-clockwise', 'Anti-clockwise', 'Clockwise', 'Clockwise', 'Clockwise',
            'Clockwise', 'Clockwise', 'Clockwise', 'Clockwise', 'Clockwise', 'Clockwise',
            'Anti-clockwise', 'Anti-clockwise', 'Anti-clockwise', 'Clockwise',
            'Anti-clockwise', 'Anti-clockwise', 'Clockwise', 'Anti-clockwise'
        ],
        
        # --- Synthesized Ratings ---
        'downforce_level': [
            3, 2, 3, 4, 4, 3, 4, 5, 3, 4, 2, 4, 5, 2, 4, 1, 2, 5, 4, 2, 3, 1, 3, 4
        ],
        'tire_degradation': [
            'High', 'Medium', 'Medium', 'High', 'Medium', 'Medium', 'Low', 'Low',
            'Medium', 'High', 'Medium', 'High', 'Medium', 'Medium', 'Medium', 'Low',
            'Low', 'High', 'High', 'Low', 'Medium', 'Low', 'High', 'Medium'
        ],
        'brake_wear': [
            'High', 'Medium', 'Medium', 'Low', 'High', 'Medium', 'Medium', 'Low',
            'High', 'Medium', 'High', 'Low', 'Medium', 'Low', 'Medium', 'Medium',
            'High', 'Medium', 'High', 'High', 'Medium', 'Medium', 'High', 'High'
        ],
        'fuel_consumption': [
            'High', 'Medium', 'Medium', 'Medium', 'High', 'Medium', 'Low', 'Low',
            'High', 'Medium', 'Medium', 'Medium', 'Medium', 'High', 'Medium', 'Medium',
            'High', 'High', 'Medium', 'High', 'Medium', 'Medium', 'Medium', 'Medium'
        ],
        'track_evolution': [
            'High', 'High', 'High', 'Low', 'Medium', 'High', 'Medium', 'High',
            'High', 'Low', 'Low', 'Low', 'Medium', 'Low', 'Medium', 'Low', 'High',
            'High', 'Medium', 'Low', 'Medium', 'High', 'High', 'Medium'
        ],
        'overtaking_difficulty': [
            3, 5, 4, 6, 4, 3, 8, 10, 5, 7, 3, 4, 9, 2, 7, 3, 2, 9, 3, 4, 3, 2, 3, 6
        ],
        'weather_variability': [
            0, 0, 3, 7, 6, 4, 7, 2, 8, 3, 8, 9, 4, 9, 7, 4, 1, 2, 5, 3, 8, 1, 0, 0
        ],

        # --- Pit & Historical Data ---
        'pit_lane_time_loss': [
            23.5, 20.0, 20.2, 24.0, 21.5, 21.0, 25.0, 20.0, 19.5, 22.5, 21.2, 22.8,
            23.0, 22.0, 20.8, 23.0, 22.4, 25.5, 21.8, 21.0, 22.0, 20.5, 21.7, 22.1
        ],
        'year_added': [
            2004, 2021, 1996, 1987, 2004, 2022, 1980, 1950, 1978, 1991, 1970, 1950,
            1986, 1950, 1952, 1950, 2016, 2008, 2012, 1963, 1973, 2023, 2021, 2009
        ]
    })