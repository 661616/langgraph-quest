# LangGraph 五大特点 Part2：并行执行 (Superstep & Branching) 深度解析

## 核心概念：LangGraph 不是「程式码管道」！

### 前置思维转换

很多人初学 LangGraph 时，会把它当作「程式碼管道」：
```
❌ 错误理解: node1 → node2 → node3 → END（顺序执行）
```

**但实际上，LangGraph 是「旗帜传递系统」：**
```
✅ 正确理解: 谁拿到旗子(flag)，谁就执行！
            多个 node 同时拿到旗子 → 并行执行
```

---

## Part 1: Superstep - 并行执行的奥秘

### 什么是 Superstep？

**Superstep = 同一轮次中并行执行的多个节点**

```python
graph.set_entry_point("n1")
graph.add_edge("n1", "n2")
graph.add_edge("n1", "n3")  # n1 同时连到 n2 和 n3
graph.add_edge("n2", "n4")
graph.add_edge("n3", "n4")
graph.add_edge("n4", END)
```

### 执行流程图解

```
        ┌─────┐
        │  n1 │  ← Superstep 1: 只有 n1 拿到旗子
        └──┬──┘
           │
      ┌────┴────┐
      ▼         ▼
    ┌───┐    ┌───┐
    │n2 │    │n3 │  ← Superstep 2: n2 和 n3 同时拿到旗子（并行！）
    └─┬─┘    └─┬─┘
      └────┬───┘
           ▼
        ┌─────┐
        │ n4  │  ← Superstep 3: n4 拿到旗子
        └─────┘
           │
           ▼
         END
```

### 关键规则

#### 规则 1: 旗帜驱动执行
- **想像每個 node 都有旗子**
- **當某個/群 node 執行完畢後，接下来連到的那個/群 node 都會拿起旗子**
- **Graph 執行的結果不是因為跑到 END，而是因為所有的 node 都不拿旗子**

#### 规则 2: 并行执行
```python
def n2(state):
    print("n2 开始")
    time.sleep(10)  # n2 睡 10 秒
    return {"value": 2}

def n3(state):
    print("n3 开始")
    time.sleep(6)  # n3 睡 6 秒
    return {"value": 3}

# 因为 n2 和 n3 在同一个 superstep，所以：
# - 它们同时开始执行
# - 总耗时是 10 秒（取最慢的）
# - 不是 10+6=16 秒！
```

#### 规则 3: 更新顺序不确定
```python
class MyState(TypedDict):
    values: Annotated[list, operator.add]

# Superstep 2: n2 和 n3 并行执行
def n2(state):
    return {"values": [2]}

def n3(state):
    return {"values": [3]}

# 虽然 n3 先打印消息，但 n4 拿到的 state 里面
# values 可能是 [2, 3] 也可能是 [3, 2]
# 顺序不确定！（虽然实际是照 add_node() 的順序）
```

**⚠️ 如果顺序很重要，请查阅官方文档 [Stable Sorting](https://langchain-ai.github.io/langgraph/)**

---

## Part 2: Branching - 分支与汇合

### 场景：多条路径最后汇合

```python
graph.set_entry_point("start")

# 分支：start 分出两条路径
graph.add_edge("start", "left_1")
graph.add_edge("start", "right_1")

# 左路径
graph.add_edge("left_1", "merge")

# 右路径
graph.add_edge("right_1", "right_2")
graph.add_edge("right_2", "right_3")
graph.add_edge("right_3", "merge")

# 汇合点
graph.add_edge("merge", END)
```

### 执行流程图解

```
                    start (s)
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
       left_1 (L1)            right_1 (R1)
          │                       │
          │                       ▼
          │                   right_2 (R2)
          │                       │
          │                       ▼
          │                   right_3 (R3)
          └───────────┬───────────┘
                      ▼
                   merge (m)
                      │
                      ▼
                     END
```

### Superstep 执行顺序

| Superstep | 执行的节点 | State 变化 |
|-----------|-----------|-----------|
| t=1 | `start` | `s` |
| t=2 | `left_1`, `right_1` | `s L1 R1` ⚠️ 顺序不一定 |
| t=3 | `merge`, `right_2` | `s L1 R1 R2 m` |
| t=4 | `right_3` | `s L1 R1 R2 m R3` |
| t=5 | `merge` (第二次) | `s L1 R1 R2 m R3 m` |

### 关键发现

#### 🔥 merge 会被执行两次！

**为什么？**
- 对 "merge" 来说，`left_1` 跟 `right_3` 都是它的上游
- 当某个上游被执行到了以后，就叫知下游「资料更新了」換你做事
- 直到所有的 node 都不会被触发，graph 才会结束

```python
def merge(state):
    print(f"merge 被调用，当前 state: {state}")
    return {"messages": ["merged"]}

# 输出:
# merge 被调用，当前 state: {'messages': ['s', 'L1', ...]}  ← 第一次
# merge 被调用，当前 state: {'messages': [..., 'R3', 'm']}  ← 第二次
```

**⚠️ 注意：在这个例子中 n4 只会执行一次！**
- 因为同一个 superstep 的 n2 和 n3 后面都是紧接着 n4
- 所以 n4 在 superstep 3 只执行一次

---

## Part 3: Wait - 控制汇合时机

### 问题：如何让 merge 等待所有上游完成后才执行？

#### ❌ 默认行为（merge 执行两次）
```python
graph.add_edge("left_1", "merge")
graph.add_edge("right_3", "merge")

# 结果: merge 在 left_1 完成后执行一次
#       merge 在 right_3 完成后又执行一次
```

#### ✅ 使用 list 实现 wait（merge 执行一次）
```python
# add_edge() 的第一个参数可以传 list
graph.add_edge(["left_1", "right_3"], "merge")

# 结果: merge 等待 left_1 和 right_3 都完成后，才执行一次
```

### 对比图解

#### 不使用 Wait
```
left_1 ──→ merge (执行第1次)
            ↓
right_3 ──→ merge (执行第2次)
            ↓
           END
```

#### 使用 Wait
```
left_1 ──┐
         ├─→ merge (等待所有上游，执行1次)
right_3 ──┘     ↓
              END
```

### 完整示例

```python
from typing import Annotated, TypedDict
from langgraph.graph.state import END, StateGraph
import operator

class BranchState(TypedDict):
    messages: Annotated[list, operator.add]

def start(state):
    return {"messages": ["start"]}

def left_1(state):
    return {"messages": ["left_1"]}

def right_1(state):
    return {"messages": ["right_1"]}

def right_2(state):
    return {"messages": ["right_2"]}

def right_3(state):
    return {"messages": ["right_3"]}

def merge(state):
    print(f"Merge 被调用，消息数量: {len(state['messages'])}")
    return {"messages": ["merged"]}

# ========== 方案 1: 不使用 wait（merge 执行两次）==========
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
workflow.add_edge("left_1", "merge")  # left_1 → merge
workflow.add_edge("right_1", "right_2")
workflow.add_edge("right_2", "right_3")
workflow.add_edge("right_3", "merge")  # right_3 → merge
workflow.add_edge("merge", END)

graph = workflow.compile()
result = graph.invoke({"messages": []})

# 输出:
# Merge 被调用，消息数量: 2  ← left_1 完成后
# Merge 被调用，消息数量: 6  ← right_3 完成后

print(result)
# {'messages': ['start', 'left_1', 'right_1', 'right_2', 'merged', 'right_3', 'merged']}
#                                                         ^^^^^^           ^^^^^^
#                                                       merge执行2次


# ========== 方案 2: 使用 wait（merge 执行一次）==========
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

# 关键：使用 list 让 merge 等待两个上游
workflow.add_edge(["left_1", "right_3"], "merge")
workflow.add_edge("merge", END)

graph = workflow.compile()
result = graph.invoke({"messages": []})

# 输出:
# Merge 被调用，消息数量: 5  ← 等待 left_1 和 right_3 都完成

print(result)
# {'messages': ['start', 'left_1', 'right_1', 'right_2', 'right_3', 'merged']}
#                                                                     ^^^^^^
#                                                                  merge执行1次
```

---

## Part 4: 深入理解 - StateSnapshot 与 metadata.step

### 如何查看当前是第几个 Superstep？

```python
from langgraph.pregel import GraphRecursionError

# 使用 stream 获取每个 step 的详细信息
for step_output in graph.stream({"messages": []}, stream_mode="debug"):
    print(step_output)

# 或者使用 get_state() 获取 StateSnapshot
state_snapshot = graph.get_state(config)
current_step = state_snapshot.metadata.get("step", 0)
print(f"当前是第 {current_step} 个 superstep")
```

### StateSnapshot 包含的信息
- `values`: 当前 state 的值
- `next`: 下一个要执行的 node(s)
- `metadata.step`: 当前 superstep 编号
- `tasks`: 待执行的任务列表

---

## Part 5: 底层原理 - Google Pregel 启发

### LangGraph 的真实身份

```
❌ 错误理解: LangGraph = 状态机 + 函数调用
✅ 正确理解: LangGraph = 图计算引擎 (受 Google Pregel 启发)
```

### Google Pregel 模型

**核心思想：Think like a vertex（像顶点一样思考）**

```python
# Pregel 的执行模型
while True:
    # 1. 每个顶点接收来自上游的消息
    messages = receive_messages()
    
    # 2. 每个顶点处理消息，更新自己的状态
    new_state = process(messages, current_state)
    
    # 3. 每个顶点发送消息给下游
    send_messages_to_neighbors(new_state)
    
    # 4. 如果所有顶点都不活跃，结束
    if all_vertices_inactive():
        break
```

### LangGraph 的实现

```python
# LangGraph 利用 Pregel 的思想
class StateGraph:
    def _execute_superstep(self, step: int):
        # 1. 找出所有拿到旗子的 node
        active_nodes = self._get_active_nodes()
        
        # 2. 并行执行这些 node
        results = asyncio.gather(*[
            node.run(self.state) for node in active_nodes
        ])
        
        # 3. 使用 reducer 合并结果
        for result in results:
            self.state = self._reduce(self.state, result)
        
        # 4. 传递旗子给下游
        self._propagate_flags(active_nodes)
```

### 为什么要这样设计？

| 传统模型 | Pregel/LangGraph 模型 |
|---------|---------------------|
| 中央控制器调度 | 节点自主决策 |
| 顺序执行 | 并行执行 |
| 难以扩展 | 天然支持分布式 |
| 状态全局共享 | 状态通过消息传递 |

**优势：**
1. **并行性**：同一 superstep 的节点可以真正并行执行
2. **可扩展性**：每个节点独立，易于分布式部署
3. **容错性**：节点失败可以重试，不影响其他节点
4. **组合性**：支持 Subgraph，实现 multi-agent 协作

---

## Part 6: 高级应用 - Subgraph 与 Multi-Agent

### Subgraph 的威力

```python
# 定义一个子图（专门负责数据处理）
data_processor = StateGraph(DataState)
data_processor.add_node("validate", validate_data)
data_processor.add_node("transform", transform_data)
data_processor.add_node("enrich", enrich_data)
data_processor.add_edge("validate", "transform")
data_processor.add_edge("transform", "enrich")

# 定义主图（包含子图）
main_graph = StateGraph(MainState)
main_graph.add_node("fetch", fetch_data)
main_graph.add_node("process", data_processor.compile())  # 嵌套子图
main_graph.add_node("save", save_data)

# 整个 data_processor 子图在 main_graph 中只是一个节点
# 但内部有自己的 superstep 执行逻辑
```

### Multi-Agent 协作示例

```python
# Agent 1: 研究员
researcher_graph = StateGraph(ResearchState)
researcher_graph.add_node("search", search_web)
researcher_graph.add_node("summarize", summarize_results)
researcher_graph.add_edge("search", "summarize")

# Agent 2: 作家
writer_graph = StateGraph(WriterState)
writer_graph.add_node("outline", create_outline)
writer_graph.add_node("draft", write_draft)
writer_graph.add_node("polish", polish_text)
writer_graph.add_edge("outline", "draft")
writer_graph.add_edge("draft", "polish")

# 主控制器
class TeamState(TypedDict):
    task: str
    research_results: Annotated[list, operator.add]
    article: str

team_graph = StateGraph(TeamState)
team_graph.add_node("researcher", researcher_graph.compile())
team_graph.add_node("writer", writer_graph.compile())
team_graph.add_edge("researcher", "writer")

# 研究员和作家作为独立的 agent，各自有自己的 superstep 执行流程
# 通过 state 共享信息
```

**优势：**
- 每个 agent 独立开发和测试
- 可以并行执行多个 agent
- 易于维护和扩展
- 符合"关注点分离"原则

---

## Part 7: 实战技巧与最佳实践

### 技巧 1: 使用 stream 观察执行过程

```python
# 推荐：使用 stream 而不是 invoke
for step in graph.stream(initial_state):
    print(f"Superstep 完成: {step}")
    # 可以实时观察每个 superstep 的结果

# 对比: invoke 只返回最终结果
result = graph.invoke(initial_state)  # 黑盒，看不到中间过程
```

### 技巧 2: 调试并行执行问题

```python
import time
from datetime import datetime

def n2(state):
    print(f"[{datetime.now()}] n2 开始")
    time.sleep(3)
    print(f"[{datetime.now()}] n2 结束")
    return {"value": 2}

def n3(state):
    print(f"[{datetime.now()}] n3 开始")
    time.sleep(3)
    print(f"[{datetime.now()}] n3 结束")
    return {"value": 3}

# 通过时间戳判断是否真的并行执行
# 如果 n2 和 n3 的开始时间几乎相同 → 并行
# 如果 n3 在 n2 结束后才开始 → 顺序执行（有问题）
```

### 技巧 3: 避免状态更新顺序依赖

```python
# ❌ 不好的做法：依赖并行节点的执行顺序
class BadState(TypedDict):
    value: int  # 没有 Annotated，会被覆盖

def n2(state):
    return {"value": 2}

def n3(state):
    return {"value": 3}

# n4 拿到的 value 是 2 还是 3？不确定！


# ✅ 好的做法：使用 Annotated + reducer
class GoodState(TypedDict):
    values: Annotated[list, operator.add]  # 累积所有值

def n2(state):
    return {"values": [2]}

def n3(state):
    return {"values": [3]}

# n4 拿到的 values 一定包含 [2, 3]（顺序可能不同，但都在）
```

### 技巧 4: 合理使用 wait

```python
# 场景：需要等待多个 API 调用完成后再处理

# ✅ 使用 wait
workflow.add_edge(["fetch_api1", "fetch_api2", "fetch_api3"], "process_all")

# 而不是
# ❌ 让 process_all 被调用 3 次
workflow.add_edge("fetch_api1", "process_all")
workflow.add_edge("fetch_api2", "process_all")
workflow.add_edge("fetch_api3", "process_all")
```

---

## Part 8: 与 Reduce 的结合 - 完整画面

### Reduce + Superstep = 强大的状态管理

```python
class ComplexState(TypedDict):
    # 累积型：适合并行节点独立贡献
    messages: Annotated[list, operator.add]
    tokens: Annotated[int, lambda x, y: x + y]
    
    # 替换型：适合顺序传递
    current_step: str
    user_id: str

def parallel_node_1(state):
    # 不需要关心其他并行节点在做什么
    return {
        "messages": ["node1 的贡献"],
        "tokens": 10,
        "current_step": "node1"
    }

def parallel_node_2(state):
    # 完全独立
    return {
        "messages": ["node2 的贡献"],
        "tokens": 15,
        "current_step": "node2"
    }

# 这两个节点在同一 superstep 并行执行
# messages: [] → ["node1 的贡献", "node2 的贡献"] (reduce)
# tokens: 0 → 25 (reduce)
# current_step: "" → "node2" (替换，顺序不确定)
```

### 心智模型

```
Superstep: 定义"谁可以同时跑"
Reduce:    定义"如何合并并行结果"
Wait:      定义"何时可以往下走"

三者结合 = 完整的并行状态管理系统
```

---

## 总结：核心要点

### 三个关键概念

1. **Superstep（并行执行）**
   - 同一轮次的节点并行执行
   - 执行时间 = max(所有节点的时间)
   - 状态更新顺序不确定（但可预测）

2. **Branching（分支汇合）**
   - 一个节点可以连到多个下游
   - 多个节点可以汇合到一个下游
   - 汇合点会被多次触发（除非使用 wait）

3. **Wait（等待机制）**
   - `add_edge(["node1", "node2"], "next")` 
   - 等待所有上游完成后才执行
   - 避免重复执行

### 金句总结

> **"Graph 执行的结果不是因为跑到 END，而是因为所有的 node 都不拿旗子"**

> **"LangGraph 不是程式码管道，而是旗帜传递系统"**

> **"Think like a vertex - 每个节点独立思考，通过消息协作"**

---

## 思考题

1. **并行 vs 顺序**：什么情况下应该让节点并行？什么情况下必须顺序？

2. **Wait 的代价**：使用 wait 让 merge 只执行一次，但也意味着必须等待所有分支完成。如果某个分支很慢怎么办？

3. **Reduce 的选择**：在并行场景下，如何选择合适的 reducer？

4. **错误处理**：如果并行节点中有一个失败了，应该如何处理？

---

## 延伸阅读

- [LangGraph Pregel 源码](https://github.com/langchain-ai/langgraph)
- [Google Pregel 论文](https://kowshik.github.io/JPregel/pregel_paper.pdf)
- [Stable Sorting 文档](https://langchain-ai.github.io/langgraph/)
- [Subgraph 最佳实践](https://langchain-ai.github.io/langgraph/)

---

## 下期预告

**LangGraph 五大特点 Part3：条件路由 (Conditional Edges)**
- `add_conditional_edges` 的深度用法
- 动态路由决策
- Human-in-the-Loop 实战

---

> 💡 **实验建议**：试着构建一个包含 3 个并行节点的 graph，让它们都连到同一个汇合点。分别尝试使用和不使用 wait，观察执行次数的差异！

