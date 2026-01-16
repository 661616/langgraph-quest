"""
生成可视化的 HTML 文件，在浏览器中查看 Graph 结构
"""

import operator
from typing import Annotated, TypedDict
from langgraph.graph.state import END, StateGraph

# ==================== 生成 HTML 可视化 ====================
def generate_html_visualization():
    """生成包含所有示例的 HTML 可视化文件"""
    
    html_content = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>LangGraph Superstep & Branching 可视化</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
        body {
            font-family: 'Arial', sans-serif;
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 {
            color: #1976d2;
            text-align: center;
            margin-bottom: 10px;
        }
        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 40px;
        }
        .example {
            background: white;
            border-radius: 8px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        .example h2 {
            color: #1976d2;
            border-bottom: 3px solid #1976d2;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }
        .description {
            background: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
            border-left: 4px solid #2196f3;
        }
        .description h3 {
            margin-top: 0;
            color: #1565c0;
        }
        .description ul {
            margin: 10px 0;
            padding-left: 20px;
        }
        .description li {
            margin: 5px 0;
        }
        .mermaid {
            text-align: center;
            margin: 20px 0;
        }
        .comparison {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }
        .comparison-item {
            background: #fafafa;
            padding: 15px;
            border-radius: 5px;
            border: 2px solid #e0e0e0;
        }
        .comparison-item h4 {
            margin-top: 0;
            color: #424242;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }
        table th {
            background: #1976d2;
            color: white;
            padding: 10px;
            text-align: left;
        }
        table td {
            padding: 10px;
            border-bottom: 1px solid #e0e0e0;
        }
        table tr:hover {
            background: #f5f5f5;
        }
        .highlight-red {
            color: #d32f2f;
            font-weight: bold;
        }
        .highlight-green {
            color: #388e3c;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <h1>🚀 LangGraph Superstep & Branching 可视化</h1>
    <div class="subtitle">并行执行 · 分支汇合 · Wait 机制</div>

    <!-- 示例 1: 基础 Superstep -->
    <div class="example">
        <h2>示例 1: 基础 Superstep - 并行执行</h2>
        <div class="description">
            <h3>💡 核心概念</h3>
            <ul>
                <li><strong>Superstep</strong>: 同一轮次中并行执行的节点集合</li>
                <li><strong>n2 和 n3</strong> 在同一个 superstep，所以并行执行</li>
                <li><strong>总耗时</strong> = max(n2耗时, n3耗时) ≠ n2耗时 + n3耗时</li>
            </ul>
        </div>
        <div class="mermaid">
graph TD
    START([开始]) --> n1
    n1[n1<br/>⏱️ Superstep 1] --> n2[n2<br/>⏱️ Superstep 2<br/>睡眠3秒]
    n1 --> n3[n3<br/>⏱️ Superstep 2<br/>睡眠2秒]
    n2 --> n4[n4<br/>⏱️ Superstep 3]
    n3 --> n4
    n4 --> END([结束])
    
    style n2 fill:#e1f5ff,stroke:#0277bd,stroke-width:3px
    style n3 fill:#e1f5ff,stroke:#0277bd,stroke-width:3px
    style n1 fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    style n4 fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
        </div>
        <table>
            <tr>
                <th>Superstep</th>
                <th>执行的节点</th>
                <th>说明</th>
            </tr>
            <tr>
                <td>t=1</td>
                <td>n1</td>
                <td>入口节点</td>
            </tr>
            <tr>
                <td>t=2</td>
                <td><span class="highlight-green">n2, n3 (并行)</span></td>
                <td>两个节点同时开始执行，耗时 3 秒</td>
            </tr>
            <tr>
                <td>t=3</td>
                <td>n4</td>
                <td>等待 n2 和 n3 都完成后执行</td>
            </tr>
        </table>
    </div>

    <!-- 示例 2: Branching 不使用 Wait -->
    <div class="example">
        <h2>示例 2: Branching - 不使用 Wait (merge 执行多次)</h2>
        <div class="description">
            <h3>⚠️ 问题</h3>
            <ul>
                <li><strong>merge 有两个上游</strong>: left_1 和 right_3</li>
                <li>每个上游完成后都会触发 merge</li>
                <li><span class="highlight-red">merge 会被执行 2 次</span></li>
            </ul>
        </div>
        <div class="mermaid">
graph TD
    START([开始]) --> start[start]
    start --> left_1[left_1]
    start --> right_1[right_1]
    left_1 -->|触发 merge| merge[merge<br/>⚠️ 执行 2 次]
    right_1 --> right_2[right_2]
    right_2 --> right_3[right_3]
    right_3 -->|再次触发 merge| merge
    merge --> END([结束])
    
    style merge fill:#ffcdd2,stroke:#c62828,stroke-width:4px
    style left_1 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style right_1 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style right_2 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style right_3 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    
    linkStyle 3 stroke:#f44336,stroke-width:3px
    linkStyle 6 stroke:#f44336,stroke-width:3px
        </div>
        <table>
            <tr>
                <th>Superstep</th>
                <th>执行的节点</th>
                <th>State 变化</th>
            </tr>
            <tr>
                <td>t=1</td>
                <td>start</td>
                <td>['start']</td>
            </tr>
            <tr>
                <td>t=2</td>
                <td>left_1, right_1</td>
                <td>['start', 'L1', 'R1']</td>
            </tr>
            <tr>
                <td>t=3</td>
                <td><span class="highlight-red">merge (第1次)</span>, right_2</td>
                <td>['start', 'L1', 'R1', <span class="highlight-red">'merge'</span>, 'R2']</td>
            </tr>
            <tr>
                <td>t=4</td>
                <td>right_3</td>
                <td>['start', 'L1', 'R1', 'merge', 'R2', 'R3']</td>
            </tr>
            <tr>
                <td>t=5</td>
                <td><span class="highlight-red">merge (第2次)</span></td>
                <td>['start', 'L1', 'R1', 'merge', 'R2', 'R3', <span class="highlight-red">'merge'</span>]</td>
            </tr>
        </table>
    </div>

    <!-- 示例 3: Branching 使用 Wait -->
    <div class="example">
        <h2>示例 3: Branching - 使用 Wait (merge 执行一次)</h2>
        <div class="description">
            <h3>✅ 解决方案</h3>
            <ul>
                <li>使用 <code>add_edge(["left_1", "right_3"], "merge")</code></li>
                <li>merge 等待 left_1 和 right_3 都完成后才执行</li>
                <li><span class="highlight-green">merge 只被执行 1 次</span></li>
            </ul>
        </div>
        <div class="mermaid">
graph TD
    START([开始]) --> start[start]
    start --> left_1[left_1]
    start --> right_1[right_1]
    left_1 -.等待.-> merge[merge<br/>✅ 执行 1 次]
    right_1 --> right_2[right_2]
    right_2 --> right_3[right_3]
    right_3 -.等待.-> merge
    merge --> END([结束])
    
    style merge fill:#c8e6c9,stroke:#2e7d32,stroke-width:4px
    style left_1 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style right_1 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style right_2 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style right_3 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    
    linkStyle 3 stroke:#4caf50,stroke-width:3px,stroke-dasharray: 5 5
    linkStyle 6 stroke:#4caf50,stroke-width:3px,stroke-dasharray: 5 5
        </div>
        <table>
            <tr>
                <th>Superstep</th>
                <th>执行的节点</th>
                <th>State 变化</th>
            </tr>
            <tr>
                <td>t=1</td>
                <td>start</td>
                <td>['start']</td>
            </tr>
            <tr>
                <td>t=2</td>
                <td>left_1, right_1</td>
                <td>['start', 'L1', 'R1']</td>
            </tr>
            <tr>
                <td>t=3</td>
                <td>right_2</td>
                <td>['start', 'L1', 'R1', 'R2']</td>
            </tr>
            <tr>
                <td>t=4</td>
                <td>right_3</td>
                <td>['start', 'L1', 'R1', 'R2', 'R3']</td>
            </tr>
            <tr>
                <td>t=5</td>
                <td><span class="highlight-green">merge (只1次)</span></td>
                <td>['start', 'L1', 'R1', 'R2', 'R3', <span class="highlight-green">'merge'</span>]</td>
            </tr>
        </table>
    </div>

    <!-- 对比 -->
    <div class="example">
        <h2>📊 对比总结</h2>
        <div class="comparison">
            <div class="comparison-item">
                <h4>❌ 不使用 Wait</h4>
                <ul>
                    <li>merge 被执行 <span class="highlight-red">2 次</span></li>
                    <li>left_1 完成 → 触发 merge</li>
                    <li>right_3 完成 → 再次触发 merge</li>
                    <li>可能导致重复处理</li>
                </ul>
            </div>
            <div class="comparison-item">
                <h4>✅ 使用 Wait</h4>
                <ul>
                    <li>merge 被执行 <span class="highlight-green">1 次</span></li>
                    <li>等待所有上游完成</li>
                    <li>避免重复执行</li>
                    <li>适合汇总处理场景</li>
                </ul>
            </div>
        </div>
    </div>

    <!-- 实际应用 -->
    <div class="example">
        <h2>🎯 实际应用：并行 API 调用</h2>
        <div class="description">
            <h3>Fan-out / Fan-in 模式</h3>
            <ul>
                <li><strong>Fan-out</strong>: 并行调用多个 API</li>
                <li><strong>Fan-in</strong>: 等待所有 API 完成后汇总</li>
                <li><strong>性能提升</strong>: 2秒 vs 4.5秒 (提升 56%)</li>
            </ul>
        </div>
        <div class="mermaid">
graph TD
    START([开始]) --> parallel_start[并行起点]
    parallel_start --> api1[获取用户数据<br/>⏱️ 2秒]
    parallel_start --> api2[获取订单数据<br/>⏱️ 1.5秒]
    parallel_start --> api3[获取产品数据<br/>⏱️ 1秒]
    api1 -.wait.-> process[处理所有数据]
    api2 -.wait.-> process
    api3 -.wait.-> process
    process --> END([结束])
    
    style api1 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style api2 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style api3 fill:#e1f5ff,stroke:#0277bd,stroke-width:2px
    style process fill:#c8e6c9,stroke:#2e7d32,stroke-width:3px
        </div>
    </div>

    <script>
        mermaid.initialize({ 
            startOnLoad: true,
            theme: 'default',
            flowchart: {
                useMaxWidth: true,
                htmlLabels: true,
                curve: 'basis'
            }
        });
    </script>
</body>
</html>
"""
    
    # 保存 HTML 文件
    output_path = "demo_superstep/superstep_visualization.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"✅ HTML 可视化文件已生成: {output_path}")
    print(f"\n📖 使用方法：")
    print(f"   1. 在浏览器中打开: file://{output_path}")
    print(f"   2. 或者在 VS Code 中右键点击文件 → Open with Live Server")
    print(f"   3. 或者运行: python -m http.server 8000")
    print(f"      然后访问: http://localhost:8000/demo_superstep/superstep_visualization.html")

if __name__ == "__main__":
    generate_html_visualization()

