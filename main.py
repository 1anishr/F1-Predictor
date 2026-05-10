import DataParser
import XGBoost

if __name__ == "__main__":
    parser = DataParser.DataParser()
    xgboost_model = XGBoost.modelGenerator()

    parser.clean_races()
    raw_df = parser.data_extract()

    final_df = parser.update_df(raw_df)

    print(final_df.head(50))

    model, dataframe = xgboost_model.train_and_evaluate(final_df)
    mock_grid_race_5 = {
        'VER': 1, 'NOR': 2, 'LEC': 3, 'SAI': 4, 'ANT': 5, 
        'PIA': 6, 'RUS': 7, 'HAM': 8, 'ALO': 9, 'STR': 10,
        'TSU': 11, 'HUL': 12, 'MAG': 13, 'ALB': 14, 'OCO': 15,
        'GAS': 16, 'BOT': 17, 'ZHO': 18, 'SAR': 19, 'LAW': 20
    }

    predicted_df = xgboost_model.predict_upcoming_race(parser, final_df, model, upcoming_year=2026, upcoming_round=5, starting_grid=mock_grid_race_5)
    print(predicted_df)