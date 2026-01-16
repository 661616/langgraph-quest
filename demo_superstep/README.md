# Superstep & Branching 示例说明

## 运行方式

```bash
# 在项目根目录运行
cd /home/narwal/Desktop/langgraph_demo_0106
python demo_superstep/superstep_branching_demo.py
```

## 示例说明

### 示例 1: 基础 Superstep（并行执行）
- 演示 n2 和 n3 如何并行执行
- 观察时间戳，验证并行性
- 观察总耗时（约 3 秒，而不是 5 秒）

### 示例 2: Branching 不使用 Wait
- 演示 merge 节点被执行多次的情况
- 理解为什么会有多个 "merge" 出现在结果中

### 示例 3: Branching 使用 Wait
- 演示如何使用 `add_edge([list], target)` 实现等待
- merge 只执行一次，等待所有上游完成

### 示例 4: 更新顺序不确定
- 运行多次观察并行节点的合并顺序
- 理解虽然不保证，但通常是一致的

### 示例 5: 实际应用场景
- 模拟并行 API 调用
- Fan-out/Fan-in 模式
- 展示实际性能提升

## 关键观察点

1. **时间戳**：注意并行节点的开始时间是否相同
2. **总耗时**：并行执行时，总耗时 = max(各节点耗时)
3. **执行次数**：观察 merge 被调用的次数
4. **顺序**：观察 state 中数据的合并顺序

## 预期输出

运行后你应该看到：
- ✅ 并行节点几乎同时开始
- ✅ 总耗时明显小于顺序执行
- ✅ 不使用 wait 时 merge 执行 2 次
- ✅ 使用 wait 时 merge 执行 1 次

