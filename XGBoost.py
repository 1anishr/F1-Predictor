
import xgboost as xgb
import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error
import matplotlib.pyplot as plt

class modelGenerator:
    def __init__(self):
        pass
    
    def train_and_evaluate(self,df):
        features = ['GridPosition', 'PrevPosition', 'AvgFinish_Last3', 'AvgFinish_Last5', 'PrevGridDelta']
        target = "Position"
        # Train on all of 2025
        train_df = df[df['Year'] < 2026].copy()

        # Test the predictions on the 4 races of 2026
        test_df = df[df['Year'] == 2026].copy()

        X_train, y_train = train_df[features], train_df[target]
        X_test, y_test = test_df[features], test_df[target]

        model = xgb.XGBRegressor(
        n_estimators=100,       
        max_depth=4,           
        learning_rate=0.1,      
        random_state=42
    )
        print("Training on 2026 races")
        model.fit(X_train, y_train)

        test_df['PredictedPosition'] = model.predict(X_test)
        test_df['PredictedPosition'] = test_df['PredictedPosition'].round()
        
        mae = mean_absolute_error(test_df['Position'], test_df['PredictedPosition'])
        print(f"Mean Absolute Error: +/- {mae:.2f} positions")
        
        #Show Feature Importance (The "Why" behind the predictions)
        xgb.plot_importance(model, importance_type='weight', title='Feature Importance (How the model thinks)')
        plt.show()
        
        return model, test_df
    
    def predict_upcoming_race(self, parser, raw_df, trained_model, upcoming_year, upcoming_round, starting_grid):
        """
        Predicts a future race by appending it to the historical data, calculating momentum, 
        and passes it to the trained model.
        """
        future_data = {
            'Abbreviation': list(starting_grid.keys()),
            'GridPosition': list(starting_grid.values()),
            'Year': upcoming_year,
            'Round': upcoming_round,
            'Position': np.nan,     
            'Status': 'Pending'
        }
        future_df = pd.DataFrame(future_data)
        
        combined_raw_df = pd.concat([raw_df, future_df], ignore_index=True)
        combined_final_df = parser.update_df(combined_raw_df)
        
        #isolating race
        upcoming_race_df = combined_final_df[
            (combined_final_df['Year'] == upcoming_year) & 
            (combined_final_df['Round'] == upcoming_round)
        ].copy()
        #Make the Prediction
        features = ['GridPosition', 'PrevPosition', 'AvgFinish_Last3', 'AvgFinish_Last5', 'PrevGridDelta']
        
        upcoming_race_df['PredictedFinish'] = trained_model.predict(upcoming_race_df[features])
        
        #Sorting and rounding
        upcoming_race_df = upcoming_race_df.sort_values(by='PredictedFinish')
        upcoming_race_df['PredictedFinish'] = upcoming_race_df['PredictedFinish'].round().astype(int)
        
        #Returning columns we carea about
        return upcoming_race_df[['Abbreviation', 'GridPosition', 'PredictedFinish', 'AvgFinish_Last3']]
        