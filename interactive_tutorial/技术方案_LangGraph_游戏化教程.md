# LangGraph 游戏化教程 - 技术方案

## 📐 技术架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────┐
│                     用户界面层                           │
│  ┌──────────┬──────────┬──────────┬──────────────────┐  │
│  │ 关卡地图 │ 学习界面 │ 代码编辑 │ 可视化面板        │  │
│  └──────────┴──────────┴──────────┴──────────────────┘  │
├─────────────────────────────────────────────────────────┤
│                     应用逻辑层                           │
│  ┌──────────┬──────────┬──────────┬──────────────────┐  │
│  │ 进度管理 │ 代码执行 │ 成就系统 │ 可视化引擎        │  │
│  └──────────┴──────────┴──────────┴──────────────────┘  │
├─────────────────────────────────────────────────────────┤
│                     数据层                               │
│  ┌──────────┬──────────┬──────────────────────────────┐│
│  │关卡内容  │用户进度  │  代码模板                     ││
│  │(JSON)    │(Storage) │  (预设)                       ││
│  └──────────┴──────────┴──────────────────────────────┘│
└─────────────────────────────────────────────────────────┘
```

---

## 🛠️ 技术栈选型

### 方案 A：纯前端（推荐 MVP）

#### 核心技术
```javascript
{
  "前端框架": "React 18 + TypeScript",
  "状态管理": "Zustand (轻量级)",
  "样式": "TailwindCSS + DaisyUI",
  "代码编辑器": "Monaco Editor (VS Code 内核)",
  "可视化": "Mermaid.js + React Flow",
  "动画": "Framer Motion",
  "代码高亮": "Prism.js",
  "构建工具": "Vite",
  "部署": "Vercel / Netlify (免费)"
}
```

#### 优势
- ✅ 快速开发，MVP 可在 4-6 周完成
- ✅ 免费部署，零服务器成本
- ✅ 性能好，用户体验佳
- ✅ 易于维护和迭代

#### 劣势
- ⚠️ 无法真正执行 Python 代码（可用预设结果）
- ⚠️ 进度仅存本地（可导出/导入）

---

### 方案 B：前后端分离（完整版）

#### 技术栈
```javascript
{
  "前端": "React 18 + TypeScript",
  "后端": "FastAPI (Python)",
  "数据库": "PostgreSQL + Redis",
  "Python 执行": "Docker 沙箱",
  "认证": "JWT + OAuth",
  "部署": "Docker + K8s"
}
```

#### 优势
- ✅ 可以真正执行用户代码
- ✅ 支持用户系统和云同步
- ✅ 可以收集数据优化内容

#### 劣势
- ⚠️ 开发周期长（3-4 个月）
- ⚠️ 需要服务器成本
- ⚠️ 安全性挑战（代码执行沙箱）

---

### 💡 推荐方案：方案 A（MVP）+ 渐进增强

**第一阶段（MVP）**: 纯前端 + 预设结果
- 快速验证想法
- 低成本试错
- 快速迭代

**第二阶段（完整版）**: 加入后端
- 真正的代码执行（Pyodide 或后端沙箱）
- 用户系统 + 云同步
- 数据分析 + 个性化推荐

---

## 📂 项目结构

```
langgraph-quest/
├── src/
│   ├── components/           # React 组件
│   │   ├── Layout/
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── Footer.tsx
│   │   ├── Map/             # 关卡地图
│   │   │   ├── WorldMap.tsx
│   │   │   ├── LevelNode.tsx
│   │   │   └── ProgressBar.tsx
│   │   ├── Lesson/          # 学习界面
│   │   │   ├── TheoryPanel.tsx
│   │   │   ├── CodeEditor.tsx
│   │   │   ├── VisualizationPanel.tsx
│   │   │   └── HintSystem.tsx
│   │   ├── CodeRunner/      # 代码执行
│   │   │   ├── Editor.tsx   # Monaco 编辑器
│   │   │   ├── Output.tsx   # 输出面板
│   │   │   └── TestRunner.tsx
│   │   ├── Visualization/   # 可视化
│   │   │   ├── GraphViewer.tsx
│   │   │   ├── StatePanel.tsx
│   │   │   ├── AnimationPlayer.tsx
│   │   │   └── MermaidRenderer.tsx
│   │   └── Achievement/     # 成就系统
│   │       ├── BadgeCard.tsx
│   │       ├── ProgressRing.tsx
│   │       └── Leaderboard.tsx
│   │
│   ├── stores/              # Zustand 状态管理
│   │   ├── userStore.ts     # 用户进度
│   │   ├── lessonStore.ts   # 当前课程状态
│   │   └── achievementStore.ts
│   │
│   ├── data/                # 静态数据
│   │   ├── worlds/
│   │   │   ├── world1-basic.json
│   │   │   ├── world2-reduce.json
│   │   │   └── world3-superstep.json
│   │   ├── achievements.json
│   │   └── codeTemplates.ts
│   │
│   ├── services/            # 业务逻辑
│   │   ├── codeRunner.ts    # 代码执行服务
│   │   ├── progressManager.ts
│   │   ├── achievementEngine.ts
│   │   └── visualizationEngine.ts
│   │
│   ├── utils/               # 工具函数
│   │   ├── storage.ts       # LocalStorage 封装
│   │   ├── validation.ts    # 代码验证
│   │   └── animation.ts     # 动画工具
│   │
│   ├── types/               # TypeScript 类型
│   │   ├── lesson.types.ts
│   │   ├── user.types.ts
│   │   └── graph.types.ts
│   │
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
│
├── public/
│   ├── images/
│   │   ├── badges/          # 成就徽章图片
│   │   ├── worlds/          # 世界背景图
│   │   └── icons/
│   └── sounds/              # 音效（可选）
│
├── docs/                    # 文档
│   ├── PRD.md
│   └── 技术方案.md
│
├── package.json
├── tsconfig.json
├── vite.config.ts
└── README.md
```

---

## 🎯 核心模块设计

### 1. 关卡数据结构

```typescript
// types/lesson.types.ts
interface World {
  id: string;
  title: string;
  description: string;
  icon: string;
  levels: Level[];
  bossLevel: BossLevel;
}

interface Level {
  id: string;
  worldId: string;
  order: number;
  title: string;
  type: 'tutorial' | 'practice' | 'challenge';
  
  // 学习内容
  theory: TheoryContent[];
  
  // 代码练习
  codeExercise?: CodeExercise;
  
  // 测试题
  quiz?: Quiz;
  
  // 可视化
  visualization: VisualizationConfig;
  
  // 解锁条件
  prerequisites: string[];  // 前置关卡 ID
  
  // 奖励
  rewards: {
    xp: number;
    badges?: string[];
  };
}

interface TheoryContent {
  type: 'text' | 'code' | 'image' | 'video';
  content: string;
  highlight?: string[];  // 需要高亮的关键词
}

interface CodeExercise {
  type: 'fill-blank' | 'fix-bug' | 'complete' | 'optimize';
  template: string;       // 代码模板
  blanks?: BlankConfig[]; // 填空配置
  tests: TestCase[];      // 测试用例
  hints: string[];        // 提示
  solution: string;       // 参考答案
}

interface TestCase {
  input: any;
  expectedOutput: any;
  description: string;
}

interface VisualizationConfig {
  type: 'mermaid' | 'react-flow' | 'custom';
  graphData: GraphData;
  animations?: AnimationStep[];
}

interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
  state: Record<string, any>;
}

interface AnimationStep {
  timestamp: number;
  activeNodes: string[];
  stateChanges: Record<string, any>;
  description: string;
}
```

### 2. 用户进度管理

```typescript
// stores/userStore.ts
import create from 'zustand';
import { persist } from 'zustand/middleware';

interface UserProgress {
  // 用户信息
  username: string;
  avatar: string;
  level: number;
  xp: number;
  
  // 关卡进度
  completedLevels: Set<string>;
  levelStars: Map<string, number>;  // 关卡 ID -> 星级(1-3)
  currentLevel: string;
  
  // 成就
  unlockedBadges: Set<string>;
  
  // 统计
  stats: {
    totalTime: number;           // 总学习时长（秒）
    codeSubmissions: number;     // 代码提交次数
    hintsUsed: number;          // 使用提示次数
    perfectClears: number;       // 3 星通关数
  };
  
  // 笔记
  notes: Map<string, string>;    // 关卡 ID -> 笔记内容
}

const useUserStore = create(
  persist<UserProgress & {
    // Actions
    completeLevel: (levelId: string, stars: number) => void;
    unlockBadge: (badgeId: string) => void;
    addXP: (amount: number) => void;
    saveNote: (levelId: string, content: string) => void;
    exportProgress: () => string;
    importProgress: (data: string) => void;
  }>(
    (set, get) => ({
      // 初始状态
      username: 'Player',
      avatar: '',
      level: 1,
      xp: 0,
      completedLevels: new Set(),
      levelStars: new Map(),
      currentLevel: '1-1',
      unlockedBadges: new Set(),
      stats: {
        totalTime: 0,
        codeSubmissions: 0,
        hintsUsed: 0,
        perfectClears: 0,
      },
      notes: new Map(),
      
      // Actions
      completeLevel: (levelId, stars) => {
        set(state => ({
          completedLevels: new Set([...state.completedLevels, levelId]),
          levelStars: new Map(state.levelStars).set(levelId, stars),
          xp: state.xp + (stars * 10),
        }));
      },
      
      unlockBadge: (badgeId) => {
        set(state => ({
          unlockedBadges: new Set([...state.unlockedBadges, badgeId])
        }));
      },
      
      addXP: (amount) => {
        set(state => ({ xp: state.xp + amount }));
      },
      
      saveNote: (levelId, content) => {
        set(state => ({
          notes: new Map(state.notes).set(levelId, content)
        }));
      },
      
      exportProgress: () => {
        const state = get();
        return JSON.stringify({
          ...state,
          completedLevels: Array.from(state.completedLevels),
          levelStars: Array.from(state.levelStars),
          unlockedBadges: Array.from(state.unlockedBadges),
          notes: Array.from(state.notes),
        });
      },
      
      importProgress: (data) => {
        const imported = JSON.parse(data);
        set({
          ...imported,
          completedLevels: new Set(imported.completedLevels),
          levelStars: new Map(imported.levelStars),
          unlockedBadges: new Set(imported.unlockedBadges),
          notes: new Map(imported.notes),
        });
      },
    }),
    {
      name: 'langgraph-quest-progress',
    }
  )
);
```

### 3. 代码执行引擎

```typescript
// services/codeRunner.ts

// MVP 版本：使用预设结果
class MockCodeRunner {
  // 预设的测试结果
  private presetResults: Map<string, any> = new Map();
  
  constructor(levelData: Level) {
    // 从关卡数据加载预设结果
    this.loadPresetResults(levelData);
  }
  
  async runCode(code: string, testCase: TestCase): Promise<RunResult> {
    // 模拟延迟
    await new Promise(resolve => setTimeout(resolve, 500));
    
    // 简单的代码验证
    const isValid = this.validateCode(code, testCase);
    
    if (isValid) {
      return {
        success: true,
        output: testCase.expectedOutput,
        executionTime: Math.random() * 100,
      };
    } else {
      return {
        success: false,
        error: '代码输出与预期不符',
        hint: '检查你的 return 语句',
      };
    }
  }
  
  private validateCode(code: string, testCase: TestCase): boolean {
    // 检查代码中是否包含必要的关键词
    // 这是简化版，实际可以更复杂
    
    // 例如：检查是否使用了 Annotated
    if (testCase.description.includes('Annotated')) {
      return code.includes('Annotated') && code.includes('operator.add');
    }
    
    return true;
  }
  
  private loadPresetResults(levelData: Level) {
    // 从关卡数据加载预设的正确结果
    if (levelData.codeExercise) {
      levelData.codeExercise.tests.forEach(test => {
        const key = JSON.stringify(test.input);
        this.presetResults.set(key, test.expectedOutput);
      });
    }
  }
}

// 完整版本：使用 Pyodide（可选）
class PyodideCodeRunner {
  private pyodide: any;
  private initialized: boolean = false;
  
  async init() {
    if (this.initialized) return;
    
    // 加载 Pyodide（约 8MB，首次加载较慢）
    this.pyodide = await loadPyodide({
      indexURL: 'https://cdn.jsdelivr.net/pyodide/v0.24.1/full/',
    });
    
    // 安装必要的包
    await this.pyodide.loadPackage(['typing', 'operator']);
    
    this.initialized = true;
  }
  
  async runCode(code: string, testCase: TestCase): Promise<RunResult> {
    await this.init();
    
    try {
      // 设置输入
      this.pyodide.globals.set('test_input', testCase.input);
      
      // 执行代码
      const result = await this.pyodide.runPythonAsync(code);
      
      // 比较输出
      const success = JSON.stringify(result) === JSON.stringify(testCase.expectedOutput);
      
      return {
        success,
        output: result,
        executionTime: 0, // Pyodide 不容易测量时间
      };
    } catch (error: any) {
      return {
        success: false,
        error: error.message,
      };
    }
  }
}

interface RunResult {
  success: boolean;
  output?: any;
  error?: string;
  hint?: string;
  executionTime?: number;
}
```

### 4. 可视化引擎

```typescript
// services/visualizationEngine.ts
class VisualizationEngine {
  private currentStep: number = 0;
  private maxSteps: number = 0;
  
  constructor(private config: VisualizationConfig) {
    this.maxSteps = config.animations?.length || 0;
  }
  
  // 生成 Mermaid 图
  generateMermaid(): string {
    const { nodes, edges } = this.config.graphData;
    
    let mermaid = 'graph TD\n';
    
    // 添加节点
    nodes.forEach(node => {
      const label = node.label || node.id;
      const shape = this.getNodeShape(node.type);
      mermaid += `    ${node.id}${shape[0]}${label}${shape[1]}\n`;
    });
    
    // 添加边
    edges.forEach(edge => {
      const arrow = edge.type === 'wait' ? '-.->' : '-->';
      mermaid += `    ${edge.from} ${arrow} ${edge.to}\n`;
    });
    
    // 添加样式
    if (this.currentStep > 0) {
      const activeNodes = this.getActiveNodes(this.currentStep);
      activeNodes.forEach(nodeId => {
        mermaid += `    style ${nodeId} fill:#4caf50,stroke:#2e7d32\n`;
      });
    }
    
    return mermaid;
  }
  
  // 播放动画
  play() {
    if (this.currentStep >= this.maxSteps) {
      this.currentStep = 0;
    }
    
    const interval = setInterval(() => {
      this.currentStep++;
      
      if (this.currentStep >= this.maxSteps) {
        clearInterval(interval);
      }
      
      // 触发重新渲染
      this.notifyUpdate();
    }, 1000);
  }
  
  // 跳转到指定步骤
  seekTo(step: number) {
    this.currentStep = Math.max(0, Math.min(step, this.maxSteps));
    this.notifyUpdate();
  }
  
  // 获取当前状态
  getCurrentState(): Record<string, any> {
    if (this.currentStep === 0) {
      return this.config.graphData.state;
    }
    
    const animation = this.config.animations![this.currentStep - 1];
    return {
      ...this.config.graphData.state,
      ...animation.stateChanges,
    };
  }
  
  private getActiveNodes(step: number): string[] {
    if (step === 0 || !this.config.animations) return [];
    return this.config.animations[step - 1].activeNodes;
  }
  
  private getNodeShape(type: string): [string, string] {
    switch (type) {
      case 'start': return ['([', '])'];
      case 'end': return ['([', '])'];
      case 'decision': return ['{', '}'];
      default: return ['[', ']'];
    }
  }
  
  private notifyUpdate() {
    // 使用事件系统通知 React 组件更新
    window.dispatchEvent(new CustomEvent('visualization-update', {
      detail: {
        step: this.currentStep,
        state: this.getCurrentState(),
      }
    }));
  }
}
```

### 5. 成就系统

```typescript
// services/achievementEngine.ts
interface Achievement {
  id: string;
  title: string;
  description: string;
  icon: string;
  condition: (progress: UserProgress) => boolean;
  rarity: 'common' | 'rare' | 'epic' | 'legendary';
}

const achievements: Achievement[] = [
  {
    id: 'first-step',
    title: '第一步',
    description: '完成第一个关卡',
    icon: '🎯',
    condition: (p) => p.completedLevels.size >= 1,
    rarity: 'common',
  },
  {
    id: 'perfectionist',
    title: '完美主义者',
    description: '获得 10 个 3 星评价',
    icon: '⭐',
    condition: (p) => {
      let count = 0;
      p.levelStars.forEach(stars => {
        if (stars === 3) count++;
      });
      return count >= 10;
    },
    rarity: 'rare',
  },
  {
    id: 'bug-hunter',
    title: 'Bug 终结者',
    description: '修复 10 个 Bug 挑战',
    icon: '🐛',
    condition: (p) => {
      // 统计完成的 fix-bug 类型关卡
      return Array.from(p.completedLevels)
        .filter(id => id.includes('bug'))
        .length >= 10;
    },
    rarity: 'epic',
  },
  {
    id: 'speed-runner',
    title: '速通玩家',
    description: '在 2 小时内完成世界 1',
    icon: '⚡',
    condition: (p) => {
      // 需要追踪每个世界的完成时间
      return p.stats.totalTime < 7200 && 
             Array.from(p.completedLevels)
               .filter(id => id.startsWith('1-'))
               .length >= 5;
    },
    rarity: 'legendary',
  },
];

export class AchievementEngine {
  checkAchievements(progress: UserProgress): string[] {
    const newlyUnlocked: string[] = [];
    
    achievements.forEach(achievement => {
      if (!progress.unlockedBadges.has(achievement.id) &&
          achievement.condition(progress)) {
        newlyUnlocked.push(achievement.id);
      }
    });
    
    return newlyUnlocked;
  }
  
  getAchievement(id: string): Achievement | undefined {
    return achievements.find(a => a.id === id);
  }
  
  getAllAchievements(): Achievement[] {
    return achievements;
  }
}
```

---

## 🎨 关键组件实现

### 1. 代码编辑器组件

```typescript
// components/CodeRunner/Editor.tsx
import React, { useRef, useEffect } from 'react';
import * as monaco from 'monaco-editor';

interface CodeEditorProps {
  initialCode: string;
  onChange: (code: string) => void;
  onRun: (code: string) => void;
  language?: string;
  readOnly?: boolean;
}

export const CodeEditor: React.FC<CodeEditorProps> = ({
  initialCode,
  onChange,
  onRun,
  language = 'python',
  readOnly = false,
}) => {
  const editorRef = useRef<HTMLDivElement>(null);
  const monacoEditor = useRef<monaco.editor.IStandaloneCodeEditor>();
  
  useEffect(() => {
    if (editorRef.current) {
      monacoEditor.current = monaco.editor.create(editorRef.current, {
        value: initialCode,
        language,
        theme: 'vs-dark',
        readOnly,
        minimap: { enabled: false },
        fontSize: 14,
        lineNumbers: 'on',
        roundedSelection: false,
        scrollBeyondLastLine: false,
        automaticLayout: true,
      });
      
      monacoEditor.current.onDidChangeModelContent(() => {
        const code = monacoEditor.current?.getValue() || '';
        onChange(code);
      });
      
      // 添加快捷键 Ctrl+Enter 运行代码
      monacoEditor.current.addCommand(
        monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter,
        () => {
          const code = monacoEditor.current?.getValue() || '';
          onRun(code);
        }
      );
    }
    
    return () => {
      monacoEditor.current?.dispose();
    };
  }, []);
  
  return (
    <div className="code-editor-container">
      <div ref={editorRef} className="h-96 border rounded-lg" />
      <div className="mt-4 flex gap-2">
        <button
          onClick={() => {
            const code = monacoEditor.current?.getValue() || '';
            onRun(code);
          }}
          className="btn btn-primary"
        >
          ▶️ 运行代码 (Ctrl+Enter)
        </button>
        <button
          onClick={() => {
            monacoEditor.current?.setValue(initialCode);
          }}
          className="btn btn-secondary"
        >
          🔄 重置代码
        </button>
      </div>
    </div>
  );
};
```

### 2. Graph 可视化组件

```typescript
// components/Visualization/GraphViewer.tsx
import React, { useEffect, useState } from 'react';
import mermaid from 'mermaid';

interface GraphViewerProps {
  mermaidCode: string;
  currentStep: number;
  maxSteps: number;
  onStepChange: (step: number) => void;
}

export const GraphViewer: React.FC<GraphViewerProps> = ({
  mermaidCode,
  currentStep,
  maxSteps,
  onStepChange,
}) => {
  const [svgCode, setSvgCode] = useState('');
  
  useEffect(() => {
    mermaid.initialize({ startOnLoad: true, theme: 'dark' });
    renderMermaid();
  }, [mermaidCode]);
  
  const renderMermaid = async () => {
    try {
      const { svg } = await mermaid.render('graph-preview', mermaidCode);
      setSvgCode(svg);
    } catch (error) {
      console.error('Mermaid render error:', error);
    }
  };
  
  return (
    <div className="graph-viewer">
      {/* Graph 显示 */}
      <div 
        className="graph-container"
        dangerouslySetInnerHTML={{ __html: svgCode }}
      />
      
      {/* 时间轴控制 */}
      <div className="timeline-controls mt-4">
        <div className="flex items-center gap-4">
          <button
            onClick={() => onStepChange(Math.max(0, currentStep - 1))}
            disabled={currentStep === 0}
            className="btn btn-sm"
          >
            ⏮ 上一步
          </button>
          
          <input
            type="range"
            min="0"
            max={maxSteps}
            value={currentStep}
            onChange={(e) => onStepChange(parseInt(e.target.value))}
            className="range range-primary flex-1"
          />
          
          <button
            onClick={() => onStepChange(Math.min(maxSteps, currentStep + 1))}
            disabled={currentStep === maxSteps}
            className="btn btn-sm"
          >
            下一步 ⏭
          </button>
        </div>
        
        <div className="text-center mt-2">
          Step {currentStep} / {maxSteps}
        </div>
      </div>
    </div>
  );
};
```

---

## 📦 关卡数据示例

```json
// data/worlds/world2-reduce.json
{
  "id": "world-2",
  "title": "世界 2: State Reduce 篇",
  "description": "掌握状态聚合的奥秘",
  "icon": "🔄",
  "levels": [
    {
      "id": "2-1",
      "worldId": "world-2",
      "order": 1,
      "title": "状态丢失问题",
      "type": "tutorial",
      "theory": [
        {
          "type": "text",
          "content": "## 问题：状态会丢失！\n\n当我们使用普通的 `dict` 或 `TypedDict` 时，如果某个 node 没有返回某个 key，它的值就会**消失**。"
        },
        {
          "type": "code",
          "content": "class MyState(TypedDict):\n    messages: list  # 普通 list\n\ndef fn_1(state):\n    return {\"messages\": [\"4\"]}\n\nresult = graph.invoke({\"messages\": [1, 2, 3]})\nprint(result)  # {'messages': ['4']}  ❌ [1,2,3] 丢失了！"
        }
      ],
      "visualization": {
        "type": "mermaid",
        "graphData": {
          "nodes": [
            { "id": "start", "label": "开始", "type": "start" },
            { "id": "fn1", "label": "fn_1", "type": "normal" },
            { "id": "end", "label": "结束", "type": "end" }
          ],
          "edges": [
            { "from": "start", "to": "fn1" },
            { "from": "fn1", "to": "end" }
          ],
          "state": { "messages": [1, 2, 3] }
        },
        "animations": [
          {
            "timestamp": 1000,
            "activeNodes": ["fn1"],
            "stateChanges": { "messages": ["4"] },
            "description": "fn_1 返回新的 messages，旧值被覆盖"
          }
        ]
      },
      "quiz": {
        "question": "为什么 [1, 2, 3] 会丢失？",
        "options": [
          { "id": "a", "text": "因为 LangGraph 有 bug", "correct": false },
          { "id": "b", "text": "因为没有使用 Annotated + reducer", "correct": true },
          { "id": "c", "text": "因为 Python 的问题", "correct": false },
          { "id": "d", "text": "因为 fn_1 写错了", "correct": false }
        ],
        "explanation": "没有 `Annotated` 时，LangGraph 会用新值**替换**旧值，而不是合并。"
      },
      "prerequisites": ["1-5"],
      "rewards": {
        "xp": 10
      }
    },
    {
      "id": "2-2",
      "worldId": "world-2",
      "order": 2,
      "title": "Annotated 魔法",
      "type": "practice",
      "theory": [
        {
          "type": "text",
          "content": "## 解决方案：使用 Annotated + Reducer\n\n`Annotated[Type, reducer]` 会告诉 LangGraph：用 `reducer` 函数来合并新旧值。"
        }
      ],
      "codeExercise": {
        "type": "fill-blank",
        "template": "import operator\nfrom typing import Annotated, TypedDict\n\nclass MyState(TypedDict):\n    messages: Annotated[list, ___]  # 填入正确的 reducer\n\ndef fn_1(state):\n    return {\"messages\": [\"4\"]}\n\nresult = graph.invoke({\"messages\": [1, 2, 3]})\nprint(result)  # 应该输出 {'messages': [1, 2, 3, '4']}",
        "blanks": [
          {
            "id": "blank1",
            "expectedAnswer": "operator.add",
            "hint": "想一想：如何合并两个列表？"
          }
        ],
        "tests": [
          {
            "input": { "messages": [1, 2, 3] },
            "expectedOutput": { "messages": [1, 2, 3, "4"] },
            "description": "测试列表合并"
          }
        ],
        "hints": [
          "提示 1: 需要一个函数来合并两个列表",
          "提示 2: operator 模块提供了 add 函数",
          "提示 3: 答案是 operator.add"
        ],
        "solution": "operator.add"
      },
      "visualization": {
        "type": "mermaid",
        "graphData": {
          "nodes": [
            { "id": "start", "label": "开始", "type": "start" },
            { "id": "fn1", "label": "fn_1", "type": "normal" },
            { "id": "end", "label": "结束", "type": "end" }
          ],
          "edges": [
            { "from": "start", "to": "fn1" },
            { "from": "fn1", "to": "end" }
          ],
          "state": { "messages": [1, 2, 3] }
        },
        "animations": [
          {
            "timestamp": 1000,
            "activeNodes": ["fn1"],
            "stateChanges": { "messages": [1, 2, 3, "4"] },
            "description": "使用 operator.add 合并，保留旧值"
          }
        ]
      },
      "prerequisites": ["2-1"],
      "rewards": {
        "xp": 20,
        "badges": ["first-reducer"]
      }
    }
  ],
  "bossLevel": {
    "id": "2-boss",
    "title": "Boss 挑战：构建聊天机器人",
    "description": "运用所学知识，构建一个完整的聊天机器人",
    "requirements": "完成世界 2 的所有关卡",
    "rewards": {
      "xp": 100,
      "badges": ["world-2-master"]
    }
  }
}
```

---

## 🚀 部署方案

### Vercel 部署（推荐）

```bash
# 1. 安装 Vercel CLI
npm i -g vercel

# 2. 登录
vercel login

# 3. 部署
vercel --prod
```

### 自定义域名
```json
// vercel.json
{
  "routes": [
    { "src": "/(.*)", "dest": "/index.html" }
  ]
}
```

---

## 📊 性能优化

### 1. 代码分割
```typescript
// 路由懒加载
const WorldMap = lazy(() => import('./components/Map/WorldMap'));
const LessonView = lazy(() => import('./components/Lesson/LessonView'));
```

### 2. 图片优化
- 使用 WebP 格式
- 懒加载图片
- 使用 CDN

### 3. 缓存策略
```typescript
// Service Worker 缓存关卡数据
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open('langgraph-quest-v1').then((cache) => {
      return cache.addAll([
        '/data/worlds/world1-basic.json',
        '/data/worlds/world2-reduce.json',
        // ...
      ]);
    })
  );
});
```

---

## 📝 下一步行动

### Week 1-2: 项目搭建
- [ ] 初始化 React + TypeScript + Vite 项目
- [ ] 配置 TailwindCSS + DaisyUI
- [ ] 搭建路由和基本布局
- [ ] 实现进度管理（Zustand + LocalStorage）

### Week 3-4: 核心功能
- [ ] 实现代码编辑器（Monaco Editor）
- [ ] 实现可视化系统（Mermaid）
- [ ] 实现测试运行器（Mock 版本）
- [ ] 制作世界 1-2 的关卡内容

### Week 5: 优化与测试
- [ ] UI/UX 优化
- [ ] 性能优化
- [ ] 内测收集反馈

### Week 6: 发布
- [ ] 部署到 Vercel
- [ ] 编写使用文档
- [ ] 正式发布

---

以上就是完整的技术方案！🎉

