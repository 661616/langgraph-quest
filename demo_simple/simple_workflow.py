from typing import TypedDict
from langgraph.graph.state import END, StateGraph

# 1. 有一个状态表。 是一个字典dict
'''
TypeDict - 编译时进行类型检查。
类型检查实际上并不会报错, 只是传递给LangGraph一个讯息: 便于后续的记忆以及Reduce。
如果宣告Mystate为普通dict, 像下列J值最后就会被忘记。
所以, 建议使用TypeDict或者Pydantic.basemodel作为state的schema
https://docs.python.org/3/library/typing.html#typing.TypedDict
'''
class Mystate(TypedDict):
    i: int
    j: int

# 2. nodes： 执行节点 - 状态表可以在此改变状态 - 执行，其实就是为了改变状态
def fn1(state: Mystate) -> Mystate:
    '''
    i = 1
    '''
    print(f"进入fn1, 现在的状态是 {state}")
    return {"i": 1}

def fn2(state: Mystate) -> Mystate:
    '''
    i = i+1 '''
    i = state["i"]  # state["i"] 就是获取状态表中的i的值,其他的FUCTINO也是可以修改的。这就引出了我们下面的问题，REDUCE.
    print(f"进入fn2, 现在的状态是 {state}")
    return {"i": i+1}

def is_big_enough(state: Mystate):
    '''
    如果状态i大于10, 则返回END, 否则返回next函数
    while True:
        i+=1
        if i > 10:
            break
    '''
    if state["i"] > 10:
        return END
    else:
        return "next"

# 3. edges 流程控制
edges = {
    "start": fn1,
}

# 4. graph
'''
if -> add_conditional_edges, source=起点, path=决定下一步给谁的function
可选: path_map=如何处理path返回的node
'''
workflow = StateGraph(Mystate)
workflow.add_node("start", fn1)
workflow.add_node("next",fn2)
workflow.add_conditional_edges(
    source="next",
    path=is_big_enough,
    path_map={
        "next": "next",  # 如果返回 "next",继续执行 next 节点
        END: END,        # 如果返回 END,结束流程
    }
)
workflow.add_edge("start", "next")
workflow.set_entry_point("start")

graph = workflow.compile()
print(graph)
r = graph.invoke({"i": 0, "j": 1000}) # 所有的节点都没有触碰J. 保留最初声明的J值。
print(r)
print("------------------------------------")
for s in graph.stream({"i": 0, "j": 1000}):
    print(s)
'''
compile()
graph.invoke() V.S. graph.stream()
node完成就打印结果 只打印有影响的。
''' 