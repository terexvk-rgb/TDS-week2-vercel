from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import numpy as np
import json
import os

app = FastAPI()

# Enable CORS for POST from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "q-vercel-latency.json")


class RequestModel(BaseModel):
    regions: list[str]
    threshold_ms: float


def load_data():
    with open(DATA_FILE) as f:
        data = json.load(f)
    return pd.DataFrame(data)


@app.post("/")
def analyze(req: RequestModel):
    df = load_data()

    df = df[df["region"].isin(req.regions)]

    result = {}

    for region in req.regions:
        region_df = df[df["region"] == region]

        if region_df.empty:
            continue

        latencies = region_df["latency_ms"]

        result[region] = {
            "avg_latency": float(latencies.mean()),
            "p95_latency": float(np.percentile(latencies, 95)),
            "avg_uptime": float(region_df["uptime"].mean()),
            "breaches": int((latencies > req.threshold_ms).sum()),
        }

    return result