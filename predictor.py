from pathlib import Path
import unicodedata
import pandas as pd
import xgboost as xgb

MODEL_PATH = Path(__file__).parent / "model"
STATS = {"PTS": "PTS", "REB": "REB", "AST": "AST", "3PM": "FG3M", "PRA": "PRA"} #name users type : name of the model


#makes names easy to match, so "Luka Doncic" finds "Luka Dončić"
def clean_name(name):
    letters = unicodedata.normalize("NFKD", name) #splits a letter and its accent into two characters
    return "".join(c for c in letters if not unicodedata.combining(c)).lower().strip()


def load_models():
    models = {}
    for stat, file_name in STATS.items():
        model = xgb.Booster()
        model.load_model(MODEL_PATH / f"{file_name}.json")
        models[stat] = model
    return models


#these run once when the API starts, so each request is fast
models = load_models()
players = pd.read_csv(MODEL_PATH / "players.csv", parse_dates=["last_game"])
players["clean_name"] = players["name"].map(clean_name)
opponents = pd.read_csv(MODEL_PATH / "opponents.csv")


def find_player(name):
    matches = players[players["clean_name"] == clean_name(name)]
    return None if matches.empty else matches.iloc[0]


def find_opponent(abbreviation):
    matches = opponents[opponents["abbreviation"] == abbreviation.upper().strip()]
    return None if matches.empty else matches.iloc[0]


def predict_over(player, opponent, home, stat, line):
    today = pd.Timestamp.today().normalize()
    game = {**player, **opponent} #joins the player's averages and the opponent's averages
    game["REST"] = (today - player["last_game"]).days
    game["HOME"] = int(home)
    game["LINE"] = line

    model = models[stat]
    features = pd.DataFrame([game])[model.feature_names].astype(float) #same columns in the same order as training
    return float(model.predict(xgb.DMatrix(features))[0])