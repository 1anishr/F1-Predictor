import pandas as pd
from fastf1.ergast import Ergast as ergast
import fastf1
from datetime import date

ergast_client = ergast()
current_date = date.today()



# I'll move everything here after I'm done
class DataParser:
    races = []
    parsed_races = []

    def __init__(self):
        pass
        # first we need to clear the races that haven't happened yet

    def clean_races(self):
        race_schedule = ergast_client.get_race_schedule(season='current')
        print(race_schedule)
        num_races = len(race_schedule)
        
        for i in range (1,num_races+1):
            self.races.append(ergast_client.get_race_schedule(season='current', round=i))

        for race in self.races:
            race_date = date.fromisoformat(str(race["raceDate"].iloc[0].date()))
            if race_date < current_date:
                self.parsed_races.append(str(race["round"].iloc[0]))

        return self.parsed_races

    def data_extract(self):
        all_race_data = []
# Pull the last full season, plus the 4 races of this season
        seasons_to_pull = [2025, 2026] 
        
        for year in seasons_to_pull:
            #For 2025 pull all 24 races.
            #For 2026 pull the parsed_races (1 through 4).
            
            races_in_year = range(1, 25) if year == 2025 else self.parsed_races

            for race in races_in_year:
                try:
                    session = fastf1.get_session(year, int(race), 'R')
                    session.load(telemetry=False, weather=False)
                    
                    race_df = session.results[['Abbreviation', 'GridPosition', 'Position', 'Status']].copy()
                    
          
                    #Creating an 'AbsoluteRaceNumber' to maintain sequence across seasons
                    race_df['Year'] = year
                    race_df['Round'] = int(race)
                    
                    all_race_data.append(race_df)
                except Exception as e:
                    print(f"Could not load {year} Race {race}: {e}")

        df = pd.concat(all_race_data, ignore_index=True)
    # ... standard cleaning steps ...
        
        #Data cleaning and preprocessing
        
        # Convert positions from strings to numeric values
        df['GridPosition'] = pd.to_numeric(df['GridPosition'], errors='coerce')
        df['Position'] = pd.to_numeric(df['Position'], errors='coerce')

        df['Position'] = df['Position'].fillna(20)
        # --- INSIDE data_extract (Line 75/76) ---
        
        #Sort chronologically by year
        df = df.sort_values(by=['Year', 'Round', 'Position']).reset_index(drop=True)
        
        return df
    
    #Inside update_df
    
    def update_df(self, df):
        # 1. Sort by Driver, Year, and Round to ensure time-series is correct per driver
        df = df.sort_values(by=['Abbreviation', 'Year', 'Round']).reset_index(drop=True)
        
        # Setting previous positions
        df['PrevPosition'] = df.groupby('Abbreviation')['Position'].shift(1)
        df['PrevGridPosition'] = df.groupby('Abbreviation')['GridPosition'].shift(1)
        df['PrevGridDelta'] = df['PrevGridPosition'] - df['PrevPosition']
        
        df['AvgFinish_Last3'] = df.groupby('Abbreviation')['PrevPosition'].transform(
            lambda x: x.rolling(window=3, min_periods=1).mean()
        )
        df['AvgFinish_Last5'] = df.groupby('Abbreviation')['PrevPosition'].transform(
            lambda x: x.rolling(window=5, min_periods=1).mean()
        )
        #Some data is missing in the first race so here, we are handling First-Race Missing Data
        df['PrevPosition'] = df['PrevPosition'].fillna(df['GridPosition'])
        df['PrevGridDelta'] = df['PrevGridDelta'].fillna(0) # Assume they stay where they start for Race 1
        df['AvgFinish_Last3'] = df['AvgFinish_Last3'].fillna(df['GridPosition'])
        df['AvgFinish_Last5'] = df['AvgFinish_Last5'].fillna(df['GridPosition'])
        
        df = df.sort_values(by=['Year', 'Round', 'Position']).reset_index(drop=True)
        
        return df