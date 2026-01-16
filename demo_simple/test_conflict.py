from typing import Annotated, TypedDict
from langgraph.graph.state import END, StateGraph
import operator

# ========== 场景1: 没有 reducer - 后面的值会覆盖前面的 ==========
print("=" * 50)
print("场景1: 没有 reducer")
print("=" * 50)

class State1(TypedDict):
    value: int  # 没有 reducer

def node_a(state: State1) -> dict:
    print(f"Node A: 设置 value = 10")
    return {"value": 10}

def node_b(state: State1) -> dict:
    print(f"Node B: 设置 value = 20")
    return {"value": 20}

workflow1 = StateGraph(State1)
workflow1.add_node("a", node_a)
workflow1.add_node("b", node_b)
workflow1.set_entry_point("a")
workflow1.add_edge("a", "b")
workflow1.add_edge("b", END)

graph1 = workflow1.compile()
result1 = graph1.invoke({"value": 0})
print(f"最终结果: {result1}")
print(f"解释: 后执行的 node_b 的值(20)覆盖了 node_a 的值(10)\n")


# ========== 场景2: 有 reducer - 会合并值 ==========
print("=" * 50)
print("场景2: 使用 operator.add 作为 reducer")
print("=" * 50)

class State2(TypedDict):
    value: Annotated[int, operator.add]  # 使用加法作为 reducer

def node_c(state: State2) -> dict:
    print(f"Node C: 添加 value = 10")
    return {"value": 10}

def node_d(state: State2) -> dict:
    print(f"Node D: 添加 value = 20")
    return {"value": 20}

workflow2 = StateGraph(State2)
workflow2.add_node("c", node_c)
workflow2.add_node("d", node_d)
workflow2.set_entry_point("c")
workflow2.add_edge("c", "d")
workflow2.add_edge("d", END)

graph2 = workflow2.compile()
result2 = graph2.invoke({"value": 0})
print(f"最终结果: {result2}")
print(f"解释: 使用 operator.add 合并: 0 + 10 + 20 = 30\n")


# ========== 场景3: 列表追加 - 常见用法 ==========
print("=" * 50)
print("场景3: 列表追加 (消息历史)")
print("=" * 50)

def append_messages(left: list, right: list) -> list:
    """自定义 reducer: 追加列表"""
    return left + right

class State3(TypedDict):
    messages: Annotated[list, append_messages]

def node_e(state: State3) -> dict:
    print(f"Node E: 添加消息 'Hello'")
    return {"messages": ["Hello"]}

def node_f(state: State3) -> dict:
    print(f"Node F: 添加消息 'World'")
    return {"messages": ["World"]}

workflow3 = StateGraph(State3)
workflow3.add_node("e", node_e)
workflow3.add_node("f", node_f)
workflow3.set_entry_point("e")
workflow3.add_edge("e", "f")
workflow3.add_edge("f", END)

graph3 = workflow3.compile()
result3 = graph3.invoke({"messages": []})
print(f"最终结果: {result3}")
print(f"解释: 使用自定义 reducer 追加: [] + ['Hello'] + ['World'] = ['Hello', 'World']\n")


# ========== 场景4: 并行节点同时修改 ==========
print("=" * 50)
print("场景4: 并行节点同时修改同一个 key")
print("=" * 50)

class State4(TypedDict):
    count: Annotated[int, operator.add]  # 使用加法 reducer

def parallel_1(state: State4) -> dict:
    print(f"Parallel 1: 添加 count = 5")
    return {"count": 5}

def parallel_2(state: State4) -> dict:
    print(f"Parallel 2: 添加 count = 3")
    return {"count": 3}

def merge_node(state: State4) -> dict:
    print(f"Merge: 当前 count = {state['count']}")
    return {}

workflow4 = StateGraph(State4)
workflow4.add_node("p1", parallel_1)
workflow4.add_node("p2", parallel_2)
workflow4.add_node("merge", merge_node)
workflow4.set_entry_point("p1")
workflow4.set_entry_point("p2")  # 两个入口点,并行执行
workflow4.add_edge("p1", "merge")
workflow4.add_edge("p2", "merge")
workflow4.add_edge("merge", END)

graph4 = workflow4.compile()
result4 = graph4.invoke({"count": 0})
print(f"最终结果: {result4}")
print(f"解释: 并行节点的结果通过 reducer 合并: 0 + 5 + 3 = 8\n")


# ========== 总结 ==========
print("=" * 50)
print("总结")
print("=" * 50)
print("""
1. 没有 reducer: 后面的值覆盖前面的值 (默认行为)
2. 有 reducer: 使用 reducer 函数合并值
3. 常用 reducer:
   - operator.add: 数字相加
   - lambda x, y: x + y: 列表/字符串拼接
   - 自定义函数: 任意合并逻辑
4. 并行节点: reducer 确保所有更新都被正确合并
""")

