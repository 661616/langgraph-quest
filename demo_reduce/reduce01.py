## Reduce 源码地址： 
## Python Annotated https://docs.python.org/3/library/typing.html#typing.Annotated

import operator
from typing import Annotated, TypedDict

from langgraph.graph.state import END, StateGraph



class MyState(TypedDict):
    # messages: list
    messages: Annotated[list, operator.add]

def fn_1(state: MyState):
    print(f"进入fn_1, 现在的状态是 {state}")
    return {"messages": ["4"]}


workflow = StateGraph(MyState)
workflow.add_node("fn_1", fn_1)
workflow.set_entry_point("fn_1")
workflow.add_edge("fn_1", END)

graph = workflow.compile()
result = graph.invoke({"messages": [1,2,3]})
print(result)
# 1. 不使用annotatedd, 则，最终结果是{'messages': ['4']}
# 2. 如果想要{'messages': [1, 2, 3, 4]} ...... 


#------------------------typing.Annotated--------------------------------
# 注释后会生成一个 Annotated[int, "must be > 10000"].__metadata__
# 告诉langgraph

# 1. 
def concat_lists(original: list, new: list) -> list:
    return original + new + ["and"]

class MyState(TypedDict):
    messages: Annotated[list, concat_lists]

def fn_1(state: MyState):
    print(f"进入fn_1, 现在的状态是 {state}")
    return {"messages": ["4"]}

workflow = StateGraph(MyState)
workflow.add_node("fn_1", fn_1)
workflow.set_entry_point("fn_1")
workflow.add_edge("fn_1", END)

graph = workflow.compile()
result = graph.invoke({"messages": [1,2,3]})
print(result)

## channel
class MyState(TypedDict):
    v: int
    total: Annotated[int, lambda x,y: x+y]

def fn_1(state: MyState):
    print(f"进入fn_1, 现在的状态是 {state}")
    return {"v": 1, "total": 1}

def fn_2(state: MyState):
    print(f"进入fn_2, 现在的状态是 {state}")
    return {"v": 100, "total": 100}

workflow = StateGraph(MyState)
workflow.add_node("fn_1", fn_1)
workflow.add_node("fn_2", fn_2)
workflow.set_entry_point("fn_1")
workflow.add_edge("fn_1", "fn_2")
workflow.add_edge("fn_2", END)

graph = workflow.compile()
result = graph.invoke({"v": 0, "total": 0})
print(result)

for s in graph.stream({"v": 0, "total": 0}):
    print(s)