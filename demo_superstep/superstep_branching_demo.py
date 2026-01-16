"""
LangGraph Superstep & Branching 实战示例
演示并行执行、分支汇合、wait 机制
"""

import time
import operator
from datetime import datetime
from typing import Annotated, TypedDict
from langgraph.graph.state import END, StateGraph


# ==================== 示例 1: 基础 Superstep（并行执行）====================
print("=" * 60)
print("示例 1: 基础 Superstep - 并行执行")
print("=" * 60)

class SuperstepState(TypedDict):
    values: Annotated[list, operator.add]
    step_info: Annotated[list, operator.add]

def n1(state):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] n1 开始执行")
    time.sleep(1)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] n1 结束执行")
    return {
        "values": [1],
        "step_info": ["n1 executed"]
    }

def n2(state):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] n2 开始执行（睡眠3秒）")
    time.sleep(3)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] n2 结束执行")
    return {
        "values": [2],
        "step_info": ["n2 executed"]
    }

def n3(state):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] n3 开始执行（睡眠2秒）")
    time.sleep(2)
    print(f"[{datetime.now().strftime('%H:%M:%S')}] n3 结束执行")
    return {
        "values": [3],
        "step_info": ["n3 executed"]
    }

def n4(state):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] n4 开始执行")
    print(f"n4 收到的值: {state['values']}")
    print(f"n4 收到的步骤信息: {state['step_info']}")
    return {
        "values": [4],
        "step_info": ["n4 executed"]
    }

# 构建 graph
workflow = StateGraph(SuperstepState)
workflow.add_node("n1", n1)
workflow.add_node("n2", n2)
workflow.add_node("n3", n3)
workflow.add_node("n4", n4)

workflow.set_entry_point("n1")
workflow.add_edge("n1", "n2")  # n1 → n2
workflow.add_edge("n1", "n3")  # n1 → n3（n2 和 n3 并行）
workflow.add_edge("n2", "n4")  # n2 → n4
workflow.add_edge("n3", "n4")  # n3 → n4
workflow.add_edge("n4", END)

graph = workflow.compile()

start_time = time.time()
result = graph.invoke({"values": [], "step_info": []})
end_time = time.time()

print(f"\n总耗时: {end_time - start_time:.2f} 秒")
print(f"最终结果: {result}")
print("\n观察：")
print("- n2 和 n3 开始时间几乎相同（并行执行）")
print("- 总耗时约 3 秒（不是 3+2=5 秒）")
print("- n4 收到的 values 可能是 [1,2,3] 或 [1,3,2]（顺序不确定）\n")


# ==================== 示例 2: Branching 不使用 Wait ====================
print("\n" + "=" * 60)
print("示例 2: Branching - 不使用 Wait（merge 执行多次）")
print("=" * 60)

class BranchState(TypedDict):
    path: Annotated[list, operator.add]

def start(state):
    print("→ start 执行")
    return {"path": ["start"]}

def left_1(state):
    print("→ left_1 执行")
    time.sleep(1)
    return {"path": ["L1"]}

def right_1(state):
    print("→ right_1 执行")
    return {"path": ["R1"]}

def right_2(state):
    print("→ right_2 执行")
    return {"path": ["R2"]}

def right_3(state):
    print("→ right_3 执行")
    return {"path": ["R3"]}

def merge_without_wait(state):
    print(f"→ merge 执行！当前 path 长度: {len(state['path'])}")
    print(f"  当前 path: {state['path']}")
    return {"path": ["merge"]}

workflow = StateGraph(BranchState)
workflow.add_node("start", start)
workflow.add_node("left_1", left_1)
workflow.add_node("right_1", right_1)
workflow.add_node("right_2", right_2)
workflow.add_node("right_3", right_3)
workflow.add_node("merge", merge_without_wait)

workflow.set_entry_point("start")
workflow.add_edge("start", "left_1")
workflow.add_edge("start", "right_1")
workflow.add_edge("left_1", "merge")  # 第一个触发点
workflow.add_edge("right_1", "right_2")
workflow.add_edge("right_2", "right_3")
workflow.add_edge("right_3", "merge")  # 第二个触发点
workflow.add_edge("merge", END)

graph = workflow.compile()
result = graph.invoke({"path": []})

print(f"\n最终结果: {result}")
print(f"merge 在 path 中出现了 {result['path'].count('merge')} 次")
print("\n观察：")
print("- merge 被执行了 2 次")
print("- 第 1 次: left_1 完成后触发")
print("- 第 2 次: right_3 完成后触发\n")


# ==================== 示例 3: Branching 使用 Wait ====================
print("\n" + "=" * 60)
print("示例 3: Branching - 使用 Wait（merge 执行一次）")
print("=" * 60)

def merge_with_wait(state):
    print(f"→ merge 执行！当前 path 长度: {len(state['path'])}")
    print(f"  当前 path: {state['path']}")
    return {"path": ["merge"]}

workflow = StateGraph(BranchState)
workflow.add_node("start", start)
workflow.add_node("left_1", left_1)
workflow.add_node("right_1", right_1)
workflow.add_node("right_2", right_2)
workflow.add_node("right_3", right_3)
workflow.add_node("merge", merge_with_wait)

workflow.set_entry_point("start")
workflow.add_edge("start", "left_1")
workflow.add_edge("start", "right_1")
workflow.add_edge("right_1", "right_2")
workflow.add_edge("right_2", "right_3")

# 🔥 关键：使用 list 让 merge 等待两个上游都完成
workflow.add_edge(["left_1", "right_3"], "merge")
workflow.add_edge("merge", END)

graph = workflow.compile()
result = graph.invoke({"path": []})

print(f"\n最终结果: {result}")
print(f"merge 在 path 中出现了 {result['path'].count('merge')} 次")
print("\n观察：")
print("- merge 只被执行了 1 次")
print("- 等待 left_1 和 right_3 都完成后才执行\n")


# ==================== 示例 4: 更新顺序不确定 ====================
print("\n" + "=" * 60)
print("示例 4: 并行节点的更新顺序不确定")
print("=" * 60)

class OrderState(TypedDict):
    values: Annotated[list, operator.add]

def parallel_a(state):
    print("parallel_a 执行")
    time.sleep(0.1)  # 故意慢一点
    return {"values": ["A"]}

def parallel_b(state):
    print("parallel_b 执行")
    return {"values": ["B"]}

def parallel_c(state):
    print("parallel_c 执行")
    return {"values": ["C"]}

def collect(state):
    print(f"collect 收到的值: {state['values']}")
    return {"values": ["collected"]}

workflow = StateGraph(OrderState)
workflow.add_node("start", lambda s: {"values": ["start"]})
workflow.add_node("parallel_a", parallel_a)
workflow.add_node("parallel_b", parallel_b)
workflow.add_node("parallel_c", parallel_c)
workflow.add_node("collect", collect)

workflow.set_entry_point("start")
workflow.add_edge("start", "parallel_a")
workflow.add_edge("start", "parallel_b")
workflow.add_edge("start", "parallel_c")
workflow.add_edge(["parallel_a", "parallel_b", "parallel_c"], "collect")
workflow.add_edge("collect", END)

graph = workflow.compile()

# 运行多次观察顺序
print("运行 3 次，观察顺序是否一致：")
for i in range(3):
    result = graph.invoke({"values": []})
    print(f"第 {i+1} 次: {result['values']}")

print("\n观察：")
print("- 虽然打印顺序可能不同（取决于执行速度）")
print("- 但最终合并到 state 的顺序通常是一致的")
print("- 这是因为 LangGraph 按照 add_node() 的顺序合并\n")


# ==================== 示例 5: 实际应用场景 ====================
print("\n" + "=" * 60)
print("示例 5: 实际应用 - 并行 API 调用")
print("=" * 60)

class APIState(TypedDict):
    results: Annotated[list, operator.add]
    total_time: Annotated[float, lambda x, y: max(x, y)]

def fetch_user_data(state):
    print("→ 正在获取用户数据...")
    time.sleep(2)  # 模拟 API 调用
    print("✓ 用户数据获取完成")
    return {
        "results": [{"source": "user", "data": "用户信息"}],
        "total_time": 2.0
    }

def fetch_order_data(state):
    print("→ 正在获取订单数据...")
    time.sleep(1.5)  # 模拟 API 调用
    print("✓ 订单数据获取完成")
    return {
        "results": [{"source": "order", "data": "订单信息"}],
        "total_time": 1.5
    }

def fetch_product_data(state):
    print("→ 正在获取产品数据...")
    time.sleep(1)  # 模拟 API 调用
    print("✓ 产品数据获取完成")
    return {
        "results": [{"source": "product", "data": "产品信息"}],
        "total_time": 1.0
    }

def process_all_data(state):
    print(f"\n→ 处理所有数据，共收到 {len(state['results'])} 个数据源")
    for result in state['results']:
        print(f"  - {result['source']}: {result['data']}")
    print(f"总耗时约: {state['total_time']} 秒")
    return {"results": [{"source": "processed", "data": "汇总结果"}]}

workflow = StateGraph(APIState)
workflow.add_node("fetch_user", fetch_user_data)
workflow.add_node("fetch_order", fetch_order_data)
workflow.add_node("fetch_product", fetch_product_data)
workflow.add_node("process", process_all_data)

workflow.set_entry_point("fetch_user")
workflow.set_entry_point("fetch_order")
workflow.set_entry_point("fetch_product")

# 等待所有 API 调用完成后再处理
workflow.add_edge(["fetch_user", "fetch_order", "fetch_product"], "process")
workflow.add_edge("process", END)

graph = workflow.compile()

start_time = time.time()
result = graph.invoke({"results": [], "total_time": 0.0})
end_time = time.time()

print(f"\n实际总耗时: {end_time - start_time:.2f} 秒")
print("\n观察：")
print("- 三个 API 并行调用，总耗时 ≈ 2 秒（而不是 2+1.5+1=4.5 秒）")
print("- 使用 wait 确保所有数据到齐后再处理")
print("- 这是典型的 fan-out/fan-in 模式\n")


# ==================== 总结 ====================
print("\n" + "=" * 60)
print("总结")
print("=" * 60)
print("""
1. Superstep: 同一轮次的节点并行执行
   - 总耗时 = max(所有节点的耗时)
   - 适合独立任务的并行处理

2. Branching: 分支会导致下游节点多次执行
   - 不使用 wait: merge 被调用多次
   - 使用 wait: merge 等待所有上游完成

3. 更新顺序: 虽然不保证，但通常按 add_node() 顺序

4. 实际应用: 并行 API 调用、Multi-Agent 协作等

5. 与 Reduce 结合: 
   - Annotated + reducer 处理并行结果
   - 每个节点独立贡献，不需要关心其他节点
""")

