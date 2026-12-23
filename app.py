from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import predictor

app = FastAPI(title="nbaAPI")


class PredictionRequest(BaseModel):
    player: str = Field(examples=["LeBron James"])
    opponent: str = Field(examples=["BOS"])
    home: bool
    stat: Literal["PTS", "REB", "AST", "3PM", "PRA"]
    line: float = Field(gt=0, lt=100, examples=[20.5])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(request: PredictionRequest):
    player = predictor.find_player(request.player)
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")

    opponent = predictor.find_opponent(request.opponent)
    if opponent is None:
        raise HTTPException(status_code=404, detail="Opponent not found")

    chance_over = predictor.predict_over(player, opponent, request.home, request.stat, request.line)
    return {
        "player": player["name"],
        "opponent": opponent["abbreviation"],
        "stat": request.stat,
        "line": request.line,
        "pick": "OVER" if chance_over > 0.5 else "UNDER",
        "confidence": round(max(chance_over, 1 - chance_over), 3),
        "last_game_used": str(player["last_game"].date())
    }