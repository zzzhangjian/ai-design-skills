# 提取指南 · Extraction Guide

看一个页面时看什么、怎么写成可检索的条目。核心原则：**写实现层面的做法，不写观感形容词；写具体数值，不写「适当」。**

## 1. 五种页面类型，各有提取重点

| 页面类型 | 重点看 | 写进哪些字段 | 典型来源 |
|---------|-------|-------------|---------|
| 整站 / 模板 | 首屏手法、滚动叙事、区块顺序、材质与配色方向、字体气质 | `Category`、`Style / Mood`、`Techniques`、`Why It Works` | awwwards、Recent、Scrolltide templates、Lovable |
| 组件 | 变体、状态（default / hover / focus / disabled / loading / error）、触发与反馈、安装方式、许可 | `Category`、`Stack`、`Install`、`Techniques`、`Access` | 21st.dev、Aceternity、Magic UI、Affect UI、Bencho、Board UI、Kobra、Arc UI、BeUI |
| 动效 | 触发、位移 / 缩放 / 模糊的量、时长与缓动、进出场是否对称、reduced-motion 降级 | `Trigger`、`Technique`、`Duration / Easing`、`Do`、`Don't` | Transitions.dev、60fps、Awwwards Elements、Recent |
| 着色器 / 3D | pass 结构、核心算法（raymarching / fbm / SDF）、uniform 接口、性能约束 | `Technique`、`Stack`、`Description` | Shadertoy、Three.js、Scrolltide shaders |
| 图表 | 图表类型、视觉变体、数据规模阈值、可访问性（是否只靠颜色） | `Chart Type`、`Visual Variant`、`Description` | Evil Charts、Board UI、Arc UI |

## 2. 怎么写 Techniques

把「看起来很高级」翻译成可复现的做法：

| 观感 | 可复现的写法 |
|------|-------------|
| 「有聚光灯的感觉」 | 径向渐变遮罩跟随光标，只照亮局部内容；悬停时内容 opacity 从 0.4 → 1 |
| 「边框在动」 | 一段高光沿边框循环（遮罩 + motion）；或 SVG 描边 + stroke-dashoffset 旋转 |
| 「卡片有层次」 | perspective + 每层 translateZ（2 / 8 / 16px），悬停时整体 translateY −4px |
| 「数字很顺」 | 大幅变化用 3D 滚筒弹跳；小幅变化只让变动的位交叉淡化 |
| 「加载不闪」 | 骨架屏延迟 150–200ms 淡入；形状匹配真实内容；快速加载时不出现 |
| 「玻璃质感」 | SVG 位移贴图折射 + 色差边缘；不支持时回退为 backdrop-filter 磨砂 |

## 3. Keywords 怎么写

- 中英混写，3～8 个；元素名 + 效果名 + 触发方式 + 常见叫法（例：`card, spotlight, hover, mask, 聚光灯`）
- 用用户会搜的词，不用只有你知道的项目代号
- 60fps 的五维是现成词表：**Element**（Button / Card / Bottom Sheet / Toast / Tabs…）× **Effect**（Blur / Bounce / Morph / Parallax / Reveal / Shimmer / Spring / Stagger…）× **Gesture**（Drag / Flick / Hold / Long Press / Pinch / Swipe…）× **Pattern**（Onboarding / Empty State / Error State / Loading / Pricing / Success State…）× **App**
- Awwwards Elements 的 46 类也是模式词表：Menu、Mouse Interaction、Loading、Scroll、Forms、Transition、Hero Image、Navigation、Pricing Page、Footer、Modal、Notification…
- Scrolltide 的材质家族：Glass、Solid、Smoke、ASCII、Paper、Light、Pixel、Particles、Grain、Metal、Aurora、Halftone…

## 4. 动效条目的数值怎么填

页面给了参数就直接抄；没给就写「未展示」，不要编。可参考的通用区间（来自 playbook，用于补 Do / Don't，不用于伪造来源数据）：

- 进出场：进入 150–250ms ease-out；退出 100–150ms、位移小
- hover 微交互：位移 ≤ 4px、时长 150–250ms
- 首屏错峰：约 100ms；高频操作 ≤ 120ms 或无动画
- 骨架屏延迟：150–200ms

## 5. 不要做的事

- 不复制受版权保护的内容或代码；只存链接、名称、一句话描述
- 不把没看到的字段猜出来；写「待补充」
- 不把个人审美偏好写成「规则」；风格取舍标 P3 / 写成「可选」
- 遵守 robots：Recent 声明 `ai-train=no, use=reference`；Shadertoy API 需 key，不要绕过
