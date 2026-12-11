# teamai-law

团队的 TeamAI 共享仓库，存放大家共用的 AI skills、rules 和 agents。

成员初始化一次之后，每次新开 AI 会话时，TeamAI 会自动把这里的内容同步到本机的 AI 工具里，不需要手动拷贝。

## 仓库结构

| 目录 | 内容 |
| --- | --- |
| `skills/` | 技能包：AI 按需加载的能力，例如生成后台页面原型 |
| `rules/` | 规范：每个会话都生效的约定，写代码时要遵守的短句 |
| `docs/` | 团队共享的文档 |
| `env/` | 团队统一的环境配置 |
| `members/` | 成员登记 |
| `teamai.yaml` | TeamAI 配置文件 |

## 加入团队

前提：本机已安装 Node.js 和 Git。

**方式一：在 AI 工具里用对话**

先让 AI 工具装好 teamai skill：

```text
帮我装好 teamai skill : https://github.com/Tencent/teamai-cli/tree/main/skills/teamai
```

再加入团队：

```text
/teamai 帮我加入团队的 TeamAI，仓库地址是 https://github.com/lihaibin928/teamai-law
```

**方式二：命令行**

```bash
npm install -g teamai-cli
teamai init https://github.com/lihaibin928/teamai-law --scope user
teamai doctor   # 自检，每一项都应通过
teamai list     # 查看团队已有的 skills、rules 等
```

`--scope user` 表示装到整个机器，所有项目都能用。

## 分享和修改 skill

1. 同步最新内容：`teamai pull`
2. 在本地修改 skill
3. 推送到团队：`teamai push --skill ~/.workbuddy/skills/<名称>`
4. TeamAI 会自动开一个分支并提交 PR，评审合并后，其他人下次开会话时自动拿到

多人同时修改同一个 skill 时，后推的人会被拦下。这时先执行 `teamai pull`，把最新的版本拿下来，在它上面重做修改，再推一次。

## 已有的 skills

### pkuse-design-generator

按 Pkuse Design 规范生成可交互的后台页面原型。

- **什么时候用**：需要做后台管理系统、数据平台、审批中心、运维看板、系统配置这类页面时。
- **输入**：一个链接、一段需求或设计文字，或者一张系统截图。
- **产出**：用 React 和 antd 搭成的独立 HTML 页面，双击就能打开，表单、表格、弹窗都是真实交互。
- **目录**：
  - `SKILL.md`：使用步骤和生成规则
  - `references/DESIGN.md`：设计规范
  - `references/scenes/`：各场景的页面规则
  - `references/prototype/`：页面模板和资源文件
  - `references/antd/`：Ant Design 组件文档
  - `scripts/`：自检脚本，检查页面溢出和控制台报错
