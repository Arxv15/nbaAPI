# NBA Prop Prediction API

[![CI](https://github.com/Arxv15/nbaAPI/actions/workflows/ci.yml/badge.svg)](https://github.com/Arxv15/nbaAPI/actions/workflows/ci.yml)

A REST API that predicts whether an NBA player will go over or under a betting line. It serves XGBoost models trained in my [NBA project](https://github.com/Arxv15/NBA-Analytic-Pipeline.git).

## Example

`POST /predict`

```json
{
  "player": "LeBron James",
  "opponent": "BOS",
  "home": true,
  "stat": "PTS",
  "line": 20.5
}
```

Response:

```json
{
  "player": "LeBron James",
  "opponent": "BOS",
  "stat": "PTS",
  "line": 20.5,
  "pick": "UNDER",
  "confidence": 0.708,
  "last_game_used": "2026-12-21"
}
```

Supported stats: `PTS`, `REB`, `AST`, `3PM`, `PRA`

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Checks that the API is running |
| POST | `/predict` | Returns a prediction |
| GET | `/docs` | Interactive documentation |

Unknown players and teams return 404. Invalid input returns 422.

## Deployment

The Docker image is stored in Amazon ECR and runs on AWS Lambda behind a public function URL. The Lambda Web Adapter lets the same image run locally, in CI and on Lambda. Warm requests return in about 200 ms.

![Live API on AWS Lambda](images/live-api.png)

## Run with Docker

```bash
docker build -t nba-api .
docker run --rm -p 8000:8000 nba-api
```

Then open http://127.0.0.1:8000/docs

## Run without Docker

```bash
pip install -r requirements-dev.txt
python -m uvicorn app:app --reload
python -m pytest
```

## How it works

1. The NBA project trains the models and exports them with each player's latest averages
2. The API loads those files once when it starts
3. Each request combines the player, opponent and line into the model's inputs

GitHub Actions runs the tests, builds the Docker image and checks that the container responds on every push.

## Limitations

- Predictions use the averages from the last export, shown as `last_game_used`
- The models do not know about injuries or lineup changes