"""
LangGraph 可视化工具
将 graph 的结构导出为图片，方便理解执行流程
"""

import operator
from typing import Annotated, TypedDict
from langgraph.graph.state import END, StateGraph

# ==================== 示例 1: 基础 Superstep ====================
class SuperstepState(TypedDict):
    values: Annotated[list, operator.add]

def n1(state): return {"values": [1]}
def n2(state): return {"values": [2]}
def n3(state): return {"values": [3]}
def n4(state): return {"values": [4]}

workflow = StateGraph(SuperstepState)
workflow.add_node("n1", n1)
workflow.add_node("n2", n2)
workflow.add_node("n3", n3)
workflow.add_node("n4", n4)
workflow.set_entry_point("n1")
workflow.add_edge("n1", "n2")
workflow.add_edge("n1", "n3")
workflow.add_edge("n2", "n4")
workflow.add_edge("n3", "n4")
workflow.add_edge("n4", END)

graph = workflow.compile()

# 生成 Mermaid 图
print("=" * 60)
print("示例 1: 基础 Superstep 图结构")
print("=" * 60)
print("\nMermaid 语法（可以复制到 https://mermaid.live/ 查看）:")
print("""
```mermaid
graph TD
    START([开始]) --> n1
    n1[n1<br/>Superstep 1] --> n2[n2<br/>Superstep 2]
    n1 --> n3[n3<br/>Superstep 2]
    n2 --> n4[n4<br/>Superstep 3]
    n3 --> n4
    n4 --> END([结束])
    
    style n2 fill:#e1f5ff
    style n3 fill:#e1f5ff
    style n1 fill:#fff9c4
    style n4 fill:#c8e6c9
    
    classDef parallel fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    class n2,n3 parallel
```
""")

# 尝试使用 LangGraph 的内置可视化
try:
    from IPython.display import Image, display
    
    # 获取 graph 的图片表示
    img = graph.get_graph().draw_mermaid_png()
    
    # 保存图片
    with open("demo_superstep/graph_superstep.png", "wb") as f:
        f.write(img)
    print("\n✓ Graph 图片已保存到: demo_superstep/graph_superstep.png")
    
except ImportError:
    print("\n⚠ 提示: 安装 pygraphviz 或在 Jupyter Notebook 中运行可以看到可视化图片")
    print("   安装: pip install pygraphviz")

except Exception as e:
    print(f"\n⚠ 可视化失败: {e}")


# ==================== 示例 2: Branching 不使用 Wait ====================
class BranchState(TypedDict):
    path: Annotated[list, operator.add]

def start(state): return {"path": ["start"]}
def left_1(state): return {"path": ["L1"]}
def right_1(state): return {"path": ["R1"]}
def right_2(state): return {"path": ["R2"]}
def right_3(state): return {"path": ["R3"]}
def merge(state): return {"path": ["merge"]}

workflow = StateGraph(BranchState)
workflow.add_node("start", start)
workflow.add_node("left_1", left_1)
workflow.add_node("right_1", right_1)
workflow.add_node("right_2", right_2)
workflow.add_node("right_3", right_3)
workflow.add_node("merge", merge)
workflow.set_entry_point("start")
workflow.add_edge("start", "left_1")
workflow.add_edge("start", "right_1")
workflow.add_edge("left_1", "merge")
workflow.add_edge("right_1", "right_2")
workflow.add_edge("right_2", "right_3")
workflow.add_edge("right_3", "merge")
workflow.add_edge("merge", END)

graph = workflow.compile()

print("\n" + "=" * 60)
print("示例 2: Branching 不使用 Wait")
print("=" * 60)
print("\nMermaid 语法:")
print("""
```mermaid
graph TD
    START([开始]) --> start[start]
    start --> left_1[left_1]
    start --> right_1[right_1]
    left_1 --> merge[merge<br/>⚠️ 执行 2 次]
    right_1 --> right_2[right_2]
    right_2 --> right_3[right_3]
    right_3 --> merge
    merge --> END([结束])
    
    style merge fill:#ffcdd2,stroke:#c62828,stroke-width:3px
    style left_1 fill:#e1f5ff
    style right_1 fill:#e1f5ff
    
    linkStyle 3 stroke:#f44336,stroke-width:2px
    linkStyle 6 stroke:#f44336,stroke-width:2px
```

说明：
- merge 有两个上游：left_1 和 right_3
- 每个上游完成后都会触发 merge
- 所以 merge 会被执行 2 次（红色标注）
""")


# ==================== 示例 3: Branching 使用 Wait ====================
workflow = StateGraph(BranchState)
workflow.add_node("start", start)
workflow.add_node("left_1", left_1)
workflow.add_node("right_1", right_1)
workflow.add_node("right_2", right_2)
workflow.add_node("right_3", right_3)
workflow.add_node("merge", merge)
workflow.set_entry_point("start")
workflow.add_edge("start", "left_1")
workflow.add_edge("start", "right_1")
workflow.add_edge("right_1", "right_2")
workflow.add_edge("right_2", "right_3")
workflow.add_edge(["left_1", "right_3"], "merge")  # 🔥 使用 list
workflow.add_edge("merge", END)

graph = workflow.compile()

print("\n" + "=" * 60)
print("示例 3: Branching 使用 Wait")
print("=" * 60)
print("\nMermaid 语法:")
print("""
```mermaid
graph TD
    START([开始]) --> start[start]
    start --> left_1[left_1]
    start --> right_1[right_1]
    left_1 -.等待.-> merge[merge<br/>✓ 执行 1 次]
    right_1 --> right_2[right_2]
    right_2 --> right_3[right_3]
    right_3 -.等待.-> merge
    merge --> END([结束])
    
    style merge fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px
    style left_1 fill:#e1f5ff
    style right_1 fill:#e1f5ff
    
    linkStyle 3 stroke:#4caf50,stroke-width:2px,stroke-dasharray: 5 5
    linkStyle 6 stroke:#4caf50,stroke-width:2px,stroke-dasharray: 5 5
```

说明：
- 使用 add_edge([list], target) 实现等待
- merge 等待 left_1 和 right_3 都完成后才执行
- 所以 merge 只被执行 1 次（绿色标注）
- 虚线表示"等待"关系
""")


# ==================== 执行顺序表格 ====================
print("\n" + "=" * 60)
print("执行顺序对比")
print("=" * 60)

print("\n不使用 Wait:")
print("""
| Superstep | 执行的节点                | State 变化           |
|-----------|---------------------------|----------------------|
| t=1       | start                     | s                    |
| t=2       | left_1, right_1           | s L1 R1             |
| t=3       | merge, right_2            | s L1 R1 m R2        |
| t=4       | right_3                   | s L1 R1 m R2 R3     |
| t=5       | merge (第2次)             | s L1 R1 m R2 R3 m   |
""")

print("使用 Wait:")
print("""
| Superstep | 执行的节点                | State 变化           |
|-----------|---------------------------|----------------------|
| t=1       | start                     | s                    |
| t=2       | left_1, right_1           | s L1 R1             |
| t=3       | right_2                   | s L1 R1 R2          |
| t=4       | right_3                   | s L1 R1 R2 R3       |
| t=5       | merge (只1次)             | s L1 R1 R2 R3 m     |
""")


# ==================== 使用建议 ====================
print("\n" + "=" * 60)
print("使用建议")
print("=" * 60)
print("""
1. 🎨 可视化工具:
   - 复制 Mermaid 代码到 https://mermaid.live/
   - 或使用 LangGraph Studio
   - 或在 Jupyter Notebook 中使用 graph.get_graph().draw_mermaid_png()

2. 🔍 调试技巧:
   - 使用 graph.stream() 观察每个 superstep 的输出
   - 添加时间戳打印，验证并行执行
   - 使用 state 中的 Annotated list 追踪执行路径

3. ⚡ 性能优化:
   - 识别可以并行的独立任务
   - 使用 wait 控制汇合点
   - 避免不必要的重复执行

4. 📚 扩展学习:
   - 尝试 3+ 条分支汇合
   - 尝试多层嵌套的分支
   - 结合 conditional_edges 实现动态路由
""")

