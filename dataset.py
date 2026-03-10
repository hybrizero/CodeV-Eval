import json
import os
import pickle
import random
from typing import Any, Dict, List

from datasets import load_dataset


def load_data(name: str) -> List[Dict[str, Any]]:
    dataset = load_dataset("data/verilog/dataset", split="train")
    data = dataset.to_list()
    transformed = {}
    for record in data:
        assert record["prompt"][1]["role"] == "user"
        problem = record["prompt"][1]["content"]
        groundtruth = pickle.loads(record["reward_model"]["ground_truth"])
        transformed[problem] = groundtruth

    random.seed(42)
    transformed = [{"problem": k, "groundtruth": v} for k, v in transformed.items()]
    random.shuffle(transformed)
    os.makedirs("data/verilog/dataset", exist_ok=True)
    json.dump(transformed, open("data/math/dataset/codev-r1-3k.json", "w"), indent=2, default=list)
    return transformed
