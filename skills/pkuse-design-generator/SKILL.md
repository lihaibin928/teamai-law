---
name: pkuse-design-generator
description: Builds interactive Pkuse Design admin page prototypes from a URL link, requirement/design text, or a system screenshot. Use whenever the user asks to create an admin management system, admin console, qiankun sub-application, CRUD data platform, approval center, operations dashboard, system configuration, or monitoring and operations application, even when they do not explicitly ask for a design-system generator.
---

# Pkuse Design Generator

按 Pkuse Design 规范交付可交互的后台页面原型。

对用户的全部回复使用简体中文：询问补全信息、进度说明和最终汇报均用中文。代码标识符、命令、路径和 Token 名称保持原样。

## 原型页面交付

用户提出**新的界面 / 页面**需求时，产出一个用 React 和 antd 搭成、可以交互的原型页。每次生成的原型页就是交付物；用户不提修改，就按这一版。

### 交付物

- **位置**：项目里没有原型时，放当前项目（AI 的工作目录）的 `docs/prototype/<模块>-<页面>.html`，一页一个文件；项目里已有原型时，按宿主自己的组织方式放（见「交付步骤」B）。`references/` 只读，不往里写原型，也不改它。
- **形态——页面**：新起的原型里，独立 HTML 页面 + 共享组件包 + 样式，不依赖 dev server，双击或任意静态服务都能打开。
- **形态——组件包与样式**：随 skill 打包，位置是 `references/prototype/vendor/protable.js`、`references/prototype/assets/theme.css`。
- **形态——`pk` 全局对象**：页面加载后有 `React`、`ReactDOM`、`createRoot`、`antd`、`icons`、`dayjs` 和中文 `locale`。
- **脚本写法**：新起的原型里，页面代码写在底部脚本里，用 `React.createElement`；必须经典脚本，不用 ES module——`file://` 下模块脚本会被拦。
- **应用框架壳**：新起的原型自带完整应用框架壳（规格见 `references/scenes/scene-frame.md`）；接入既有原型时，用宿主已有的壳、菜单和路由，不另起一套。
- **框架内容**：顶栏右侧操作区、侧边菜单收起按钮由组件包自动挂上；新起的原型里，顶栏一级导航、侧边菜单和页面内容由页面脚本渲染，模板里有现成写法。
- **切图资产**：顶栏底图、侧栏底图、徽标和字体用 `references/prototype/assets/` 里那几份。
- **卡片与 CSS 变量**：白卡片用 `.page-card`，多卡片外层用 `.page-cards`；颜色和间距用 `theme.css` 的 CSS 变量（如 `var(--primary)`），不写死色值。
- **交互**：全部用真实组件——Form 校验、Table 筛选和分页、弹窗、反馈都是 antd 的真实行为；页面上出现的操作都要有响应，暂未开放的能力不画入口。
- **演示数据**：贴着业务的真实感数据，不用 Lorem；默认态必须有；空 / 错误 / 禁用 / 只读态有差异的，另出 `<页面>-empty.html`、`<页面>-readonly.html` 等变体或同页并列。
- **例外**：已有页面的小改动（文案、列、显隐、样式微调）不必出原型。

### 数据档位（按需选一档，默认接 mock）

- **接 mock（默认）**：什么时候用——用户没提数据要求，或拿不准用哪档；怎么做——mock 写在页面内置，主流程端到端走得通：列表 → 新建 / 编辑 → 提交 → 回到列表，提交的内容能在列表里看到，列表和表单可在同一文件用 hash 路由切换，也可拆成多文件用 URL 参数传记录；边界——数据只存在内存里，刷新后还原。
- **localStorage 持久化**：什么时候用——用户要求刷新不丢，或要把录好的数据带给别人；怎么做——改用浏览器 localStorage，并可加「导出 JSON」；边界——数据只存在当前浏览器，不随文件走（Chrome 下 `file://` 直接打开也能读写，其他浏览器未验证）。
- **不接 mock**：什么时候用——用户明确只要看某一页的版式；怎么做——操作只做页面内反馈（提示、关闭弹窗），不串流程；边界——没有可端到端验证的流程。
- **拿不准按接 mock 出，并在汇报里说明；mock 的边界要如实告诉用户**：数据只存在原型里；多人同时使用、服务端规则兜底、接真实接口，都要在原型之外的正式实现里做。

### 交付步骤

先看当前项目里有没有现成的原型：`docs/prototype/`（或用户指定的目录）下有没有带顶栏、侧边菜单或路由的 HTML 页，以及 `docs/vendor/`、`docs/assets/`。没有就走 A，已有就走 B。判断结果和依据写进汇报。

**A. 新起一个原型**

1. 把 `references/prototype/_template.html` 复制到当前项目 `docs/prototype/`，改成 `<模块>-<页面>.html`。
2. 把 `references/prototype/vendor/` 和 `references/prototype/assets/` 复制到当前项目 `docs/` 下，与 `prototype/` 并排；页面里的 `../vendor/`、`../assets/` 不用改。这一步要早做，否则复制出来的页打开是坏的。
3. 在模板页底部的脚本里写页面：用 `React.createElement`；列表和表单可用 hash 路由在同一文件切换，或拆成多文件用 URL 参数传记录。
4. 按选定的数据档位接数据，补演示数据和空 / 错误 / 禁用 / 只读态。
5. 自检：在 skill 目录下跑 `NODE_PATH=/tmp/pkuse-check/node_modules node scripts/check_page.cjs <当前项目>/docs/prototype/<页面>.html /tmp/pkuse-shots`。它在 1440 与 1280 宽各截一张图（`/tmp/pkuse-shots/1440.png`、`/tmp/pkuse-shots/1280.png`），量横向溢出、收控制台报错，有问题就非零退出；截图要自己看一眼版式，脚本只看得出溢出和报错。首次用先装一次：`npm i --prefix /tmp/pkuse-check playwright`；缺浏览器时再跑 `/tmp/pkuse-check/node_modules/.bin/playwright install chromium`。装不上就手开浏览器按「交付前核对」逐条过，并在汇报里写明自动化自检没做。页面带路由标识时把它一起传给脚本（如 `docs/prototype/sx-warn.html#m10`）；应用壳整屏不滚动时，`fullPage` 截图只有一屏，主显示区里的长内容要另外核对。
6. 按「输出摘要」用中文汇报。

**B. 接入既有原型**

1. **先读懂宿主再动手**：入口页有哪些、页面怎么切换（hash / 多文件 / URL 参数）、菜单在哪注册、页面内容组件在哪注册、有哪些共用组件（查询区、表格、弹窗）。在汇报里用一两句写明看到的结构。
2. **新页面只写「页面内容」，按宿主的方式挂进壳**：在宿主注册菜单项和路由的地方各加一处；页面代码按宿主的组织方式放——宿主把共享逻辑拆成独立 js，新页也拆成一个独立文件；宿主写在页面底部，新页也写在底部。不复制 `_template.html`，不新建第二套顶栏和菜单。
3. **资源缺失才补，已有一律先比对**：`docs/vendor/`、`docs/assets/` 已存在时逐个比对，只复制缺失的文件；同名文件内容不同时不要覆盖，在汇报里列出差异，问用户要不要换成 skill 的新版。
4. **共用组件**：宿主有的优先复用。宿主的通用实现表达不了这一页的列或动作时（例如按列名猜不出「超期天数」「转办」），这一页单独写，不要硬塞。宿主组件与规则不一致时（例如查询区在 1440 宽下异常折叠），保持和既有页面一致，不要为了新页合规去改宿主；把不一致的地方写进汇报，用户要求时才修。
5. **自检与回归**：照 A 第 5 步跑自检脚本，把路由标识一起传给它（如 `docs/prototype/sx-warn.html#m10`）；另外逐个打开被改动的宿主入口页做回归，确认无控制台报错、原有菜单仍能跳转。

### 交付前核对

- 页面双击能打开。
- `vendor/`、`assets/` 在项目 `docs/` 下齐备（走 A 时复制过去，走 B 时只补缺失的）。
- 主流程端到端走得通，提交的内容在列表里能看到。
- 默认态齐全。
- 空 / 错误 / 禁用 / 只读态按需齐全。
- 1440 与 1280 宽无横向溢出。
- 文字对比度够。
- 每个可见操作都有响应。
- 走 B 时：没有复制模板，没有新建第二套壳；新页面能从宿主菜单进入。
- 走 B 时：同名资源的差异已列进汇报，没有静默覆盖。
- 走 B 时：被改动的宿主入口页回归无报错。

## 输入源

接受以下任意一种输入，可同时提供多种互补：

1. **URL 链接**：目标系统或参考设计的页面地址。用浏览器打开实际渲染内容，提取信息架构、菜单层级、核心列表、表单字段与操作入口；无法访问时明确说明，并降级为按其余输入推断。
2. **需求设计文字**：一段需求或设计描述。从中提取应用名、核心实体、角色、关键操作与状态要求；描述含糊、不足以定页面结构时，按工作流第 2 步追问。
3. **系统设计截图**：现有系统的界面截图。按截图还原页面结构、菜单层级、表格列、表单控件与操作入口；截图中的可见信息优先于其他输入的推断。

多种输入同时提供时交叉比对，以覆盖信息最全的一份为准；相互矛盾的地方向用户确认后再动手。

## 工作流

1. 识别输入源（见「输入源」），解析出场景、实体、角色与操作，判断应用场景（数据管理、审批流程、监控运维、仪表盘或系统配置）。
2. 只询问会改变页面结构且无法可靠推断的信息：应用名、核心实体、角色、关键操作或特殊字段。
3. 读 `references/DESIGN.md`，连同本文件的「Pkuse 生成规则」作为设计依据；再按「参考资料」里 `scenes/` 的对应关系，只读要做的场景对应的文件。
4. 按「参考资料」的顺序读组件文档：先读 `references/antd/components/INDEX.md`，再只打开实际用到的 `references/antd/components/<name>.md`；拆分文件缺 API 属性表时跑 `python3 scripts/antd_section.py <组件名>`，缺示例再加 `--part 代码演示`，不要整份阅读。
5. 按「原型页面交付」先判断走 A 还是 B，再照对应步骤出原型页，交付前逐条过「交付前核对」。
6. 按「输出摘要」用中文汇报。

## 参考资料

`references/` 下有四样内容。设计规范仓库里的预览站（`docs/design-preview/`）是给人阅读规范的，不是生成页面的素材来源——生成以本文件的规则和 `references/` 里的文件为准；`references/prototype/` 里的页面模版可以直接打开，是生成页面时的视觉参考。

- `DESIGN.md`：Pkuse 的设计规范，在 Ant Design 官方 `design.md` 的基础上自定义——沿用官方的 Design Token 和九节结构（概述、色彩、字体、布局、层级与深度、形状、组件、对与错、定制），规范名称和正文表述按 Pkuse Design 写。具体页面的项目规则写在本文件的「Pkuse 生成规则」或 `scenes/` 里对应的场景文件。
- `scenes/`：各场景的页面规则，一个场景一个文件，只管对应的那个场景；属于某个场景的规则写在这里，通用的写进本文件的「Pkuse 生成规则」。文件名和页面模版同名：`references/scenes/<名字>.md` 是规则，对应的页面模版在 `references/prototype/<名字>.html`——做这个场景时打开模版页对照布局和样式，以规则文字为准。按要做的东西选读：
  - 应用框架（顶栏、侧边菜单、主显示区、切图资产）→ `scene-frame.md`
  - 首页（工作台）→ `scene-home.md`（初版，随预览页迭代）
  - 新建 / 编辑表单 → `scene-entry.md`（表单页模版）
  - 数据列表 → `scene-display.md`（列表页模版）
  - 报表（汇总表格 + 合计 + 导出）→ `scene-report.md`（初版，随预览页迭代）
  - 统计（指标卡 + 图表的看板）→ `scene-stats.md`（初版，随预览页迭代，图表库待定）
  - 样式细节以 `references/prototype/assets/theme.css` 为准。
- `prototype/`：原型页起始模板 `_template.html`、六个页面模版 `scene-*.html`（视觉参考），以及组件包 `vendor/protable.js` 和样式 `assets/`（`theme.css`、切图、字体）。把 `_template.html` 复制到当前项目的 `docs/prototype/` 改名使用，`vendor/` 和 `assets/` 复制到项目的 `docs/` 下（和 `prototype/` 并排），模板里的相对路径不用改；`scene-*.html` 和规则文件同名，直接打开对照即可（它们引用同级的 `assets/`、`vendor/`）；`_template.html` 里的 `../vendor/`、`../assets/` 是按复制到项目后的位置写的。
- `antd/`：antd 官方资料，原文和从原文拆出的摘要放在一起。
  - `components/`：按组件拆好的摘要，一个组件一个文件，只保留 antd 官方内容——简介、何时使用、第一个示例和语义槽，**不含 API 属性表**。先读 `INDEX.md` 确定用哪些组件，再只打开实际用到的 `<name>.md`；Pkuse 对各组件的用法约定在本文件的「组件使用约定」。
  - `llms-full-cn.txt`、`llms-semantic-cn.md`：两份官方快照，是权威原文，不要整份阅读，也不要整节读（table 整节 138KB，体积几乎全在「代码演示」）。拆分文件缺 API 属性表时，在 skill 目录下跑 `python3 scripts/antd_section.py <组件名>`：默认只输出该组件的 API 部分（从 `## API` 到 Semantic DOM / 主题变量 / FAQ 等终止标题之前，含 `Form.Item` 这类子节）。要看示例再加 `--part 代码演示`——这一节很大（table 118KB），只在确实要抄示例时开。`llms-full-cn.txt` 是组件文档全文（属性表、全部示例、主题变量、FAQ）；`llms-semantic-cn.md` 是组件的语义结构（部件、用法示例、DOM 结构），用 `--semantic` 取；`--list` 列出全部组件和各自体积——拆分文件里没有「语义槽」一节的组件，官方也未提供语义描述，不必去取。

两份快照抓取自 `https://ant.design/llms-full-cn.txt` 与 `https://ant.design/llms-semantic-cn.md`（2026-08-24）。`components/` 由 `python scripts/split_antd_docs.py` 从快照生成，更新快照后重新运行它。组件文件不要手改（重新生成会被冲掉）；新的项目规则写进本文件的「Pkuse 生成规则」或 `scenes/` 里对应的场景文件，不要加到组件文件里，也不要改 `DESIGN.md`。

## Pkuse 生成规则

Pkuse Design 是北大软件的企业级 React UI 设计系统：以 Ant Design v6 为视觉与交互基线，沿用其 Natural、Certain、Meaningful、Growing 四条价值观。规范全文见 `references/DESIGN.md`（在官方 [design.md](https://ant.design/design.md) 基础上自定义）。第一版直接采用 Ant Design 默认主题，不另造品牌色。

以下是部门叠加约定，不是 antd 官方内容，与基线不矛盾，所有页面都适用；只属于某个场景的规则在 `references/scenes/`。

### 色彩

色板、预设色、语义色的原则见 `references/DESIGN.md`「色彩」；部门叠加的约定只有：

- 品牌主色固定为 Ant Design 默认蓝 `#1677FF`（`colorPrimary`），不另造品牌色。
- `#52C41A` 是 `colorSuccess`，只表示成功/正常状态，不能当品牌色、顶栏、侧栏、页面底色或主按钮。不要使用墨绿、森林绿、青绿色皮肤（例如 `#12372a`、`#176b4d`、`#f2f5f2` 这类自定义绿色壳层）。
- 使用 `ConfigProvider` 的 Token；不要硬编码颜色，也不要硬编码可用 Token 表达的间距。

### 必守规则

- 冲突时以 Natural、Certain、Meaningful、Growing 作为决策准则。
- 间距对齐 4px 网格，采用默认 14px 企业后台密度。
- 表格、表单、导航、浮层和反馈优先使用 Ant Design 组件，不要先造自定义等价物。
- 反馈与占位提示一律用 Ant Design 组件：应用根节点用 `App` 包裹（配合 `ConfigProvider`），提示经 `App.useApp()` 的 `message` / `modal` / `notification` 调用；禁止 `window.alert` / `window.confirm` / `window.prompt`。原型里“模块不在范围内”“表单未实现”这类占位提示也走 `message.info`，不用原生弹窗。
- 必须覆盖 hover、focus、loading、empty、error、disabled 和无权限状态。
- antd v6 组件 API 以 `color` / `variant` 模型为准：虚线按钮用 `variant="dashed"`，旧 `dashed` 布尔属性已废弃不生效。

### 组件使用约定

Pkuse 对各组件的用法约定。与「必守规则」和 `references/DESIGN.md`「组件」重复的条目不再重列——按钮唯一主导、Input / Select 的尺寸与焦点、Tabs / Menu 的选中态、表头、不做斑马纹、Tag / Alert / Badge 的视觉都在 DESIGN.md；`references/antd/components/` 里的组件文件只保留官方内容。这里只写用法和实现上的补充：

- **改外观**：优先用组件的语义槽 `classNames` / `styles`，不要写无前缀的 `.ant-*` 选择器。
- **Button**：危险操作用 `danger`，并配合 `Popconfirm` 或确认对话框；同一决策面除主按钮外的操作降为 default / link / text。
- **Input / Select**：`Select` 选项量大时（几十项以上）必须开 `showSearch` 并用 `optionFilterProp` 指定过滤字段；上百项时按语义分组建 `options`（`{ label, options: [...] }`），保持默认虚拟滚动不要关闭。
- **Form**：筛选条与编辑表单都用 `Form`，提交走类型化 Service；校验失败定位到字段，保留已输入内容。
- **Table**：列表主界面用表格，不要用卡片宫格替代；删除 / 批量操作必须确认，并校验权限。
- **Tabs / Menu**：不要自造导航皮肤；应用框架的顶栏与侧边菜单是定制样式，见 `references/scenes/scene-frame.md`「应用框架」。
- **Alert / Result / Tag / Badge**：401 与 403、404、5xx 使用不同的 Result，不要收成同一条文案；Tag 只表示分类或非关键状态，不用作主操作或危险确认。
- **Empty / Spin**：空数据保留查询区，区分「无数据」和「无搜索结果」；加载用 Spin / Skeleton，不要换绿色骨架屏。

## 设计决策

做页面时：

- 选择 Token、密度或主题时，阅读 `references/DESIGN.md`（在 Ant Design 官方 design.md 基础上自定义）。
- 遵循 `references/scenes/` 里对应场景的文件：场景规则覆盖「Pkuse 生成规则」，Pkuse 生成规则覆盖 antd 基线，适用范围小的为准。场景文件里与 antd 默认值不同的地方（如主显示区背景、侧边菜单选中态）是有意覆盖，不要改回默认。
- 应用框架、表单页、列表页、报表页、统计页的尺寸、配色和结构以场景规则和同名模版页为准，不要凭记忆写数值；其中列出的切图与字体资产用 `references/prototype/assets/` 里那几份。
- 新增 / 编辑是独立页面：从列表进入表单页，完成后返回列表，不用 Drawer 或 Modal 承载新增 / 编辑（规则见 `references/scenes/scene-display.md`）。
- 列表行的查看 / 详情用 Drawer 展示，确认类轻交互才用 Modal；详情不单独做路由页。

## 输出摘要

用简体中文返回：

- 原型页：页面路径、mock 怎么接的（能走通 / 持久化 / 只看版式）、mock 的边界，以及自检结果。
