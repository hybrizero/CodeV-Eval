from eval.tools.eval_codev import (
    extract_verilog,
    verify_one_sample_wrapper,
)


def verify_func(sample: dict, ground_truth, timeout_score: float = 0) -> float:
    solution_str = sample["response"]
    # gts = pickle.loads(ground_truth)
    gts = ground_truth

    def calc_reward(solution_str, ground_truth):
        extracted_answer = extract_verilog(solution_str)
        if extracted_answer is None:
            reward = 0.0
        else:
            result = verify_one_sample_wrapper((ground_truth, extracted_answer))
            if result["correct"]:
                reward = 1.0
            else:
                reward = 0.0
        return reward

    rewards = [calc_reward(solution_str, gt) for gt in gts.values()]
    reward = max(rewards)
    return reward
