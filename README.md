# CodeV-R1 Eval Tool

本项目通过自动生成 testbench，对候选 Verilog 代码（DUT）与参考实现（Golden）做等价性验证。

核心入口：
- `verify.py` 中的 `verify_func(sample, ground_truth)`
- `eval/tools/eval_codev.py` 中的 `verify_one_sample_wrapper((golden, dut_code))`

## 1. 环境准备

### 1.1 Python
推荐 Python 3.10+。

安装依赖（按当前代码导入项整理）：

```bash
pip install datasets psutil networkx
```

### 1.2 安装 iVerilog
验证流程会调用 `iverilog` 编译并运行 testbench

## 2. 验证流程原理

`verify_one_sample_wrapper` 的内部流程如下：

1. 读取 Golden 与 DUT Verilog 代码。
2. 自动识别顶层模块（`auto_top`）。
3. 根据端口信息生成随机激励 testbench。
4. 生成临时文件到：
   - `./tmp/testcase/<uid>_gold.v`
   - `./tmp/testcase/<uid>_dut.v`
   - `./tmp/work/<uid>/tb.v`、`gate.v`
5. 执行：
   - `iverilog -g2012 -o <tb_dir>/tb.vvp -s testbench <tb_dir>/*.v`
   - 运行 `tb.vvp` 并注入 `+seed +outerLoopNum +innerLoopNum` 参数
6. 解析输出中的 `Error rate` 和 `All tests passed.` 判断结果。

## 3. 最小可运行示例（推荐）

在仓库根目录执行：

```bash
python - <<'PY'
from eval.tools.eval_codev import verify_one_sample_wrapper

# 参考实现（golden）
golden = {
    "code": """
module top(
    input  wire a,
    input  wire b,
    output wire y
);
assign y = a & b;
endmodule
""",
    "input_port_width": [("a", 1), ("b", 1)],
    "output_port_width": [("y", 1)],
    "clock_port_polarity": [],
    "reset_port_polarity_sync": []
}

# 待验证实现（dut）
dut_code = """
module top(
    input  wire a,
    input  wire b,
    output wire y
);
assign y = a & b;
endmodule
"""

result = verify_one_sample_wrapper((golden, dut_code))
print(result)
PY
```

预期输出类似：

```text
{'correct': True, 'error_rate': 0.0, 'detail': (...)}
```

## 4. 与 `verify_func` 对接方式

`verify_func(sample, ground_truth)` 的输入约定：

- `sample["response"]`：必须包含 fenced code block，格式为：

````text
```verilog
<你的 Verilog 代码>
```
````

- `ground_truth`：字典，值为多个 `golden` 对象（结构同上示例中的 `golden`）。

函数会：

1. 从 `sample["response"]` 中提取最后一个 ```verilog 代码块；
2. 对 `ground_truth` 中每个 golden 执行一次验证；
3. 只要有一个通过，reward 记为 `1.0`，否则 `0.0`。

## 6. 目录说明

- `verify.py`：reward 计算入口，封装了提取 + 验证。
- `eval/tools/eval_codev.py`：单样本验证与超时控制。
- `eval/tools/verify.py`：testbench 生成、`iverilog` 编译运行与结果判定。
