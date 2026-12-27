<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
  <img src="./assets/hero-dark.svg" alt="熊潇华 @xxh11432" width="100%" />
</picture>

<br />

<a href="https://xxh11432.github.io/"><strong>个人主页</strong></a> &nbsp;·&nbsp;
<a href="https://www.gitstars.cn/"><strong>GitStarts 在线体验</strong></a> &nbsp;·&nbsp;
<a href="#-开源项目矩阵"><strong>开源项目</strong></a> &nbsp;·&nbsp;
<a href="#-技术栈"><strong>技术栈</strong></a> &nbsp;·&nbsp;
<a href="#-github-数据"><strong>统计数据</strong></a> &nbsp;·&nbsp;
<a href="mailto:szhxx777@163.com"><strong>Email</strong></a>

</div>

---

### `01 / ABOUT`

嗨，你好，我是 **熊潇华（小熊同学）**，目前在 **重庆大学（Chongqing University）**。

专注 **Java 后端工程**（Spring Boot · MySQL · Redis），同时持续探索 **AI Agent / RAG 工程化**、**全栈 Web（Next.js 16 / TypeScript）** 与 **原生 Android（Material 3）**，注重**证据优先、端到端闭环、可观测性与简洁可复用的架构设计**。

> *"We're making the world a better place. Through constructing elegant hierarchies for maximum code reuse and extensibility."*

---

### `02 / FLAGSHIP` · [GitStarts](https://github.com/xxh11432/GitStarts) · [在线体验 →](https://www.gitstars.cn/)

> **有个想法，先问一句。** 从「GitHub 热门仓库聚合」演进为「输入想法 → 匹配开源项目 → AI 深读 → 横向对比 → 决策沉淀」的 AI 开源方案决策平台。

```text
用户想法 ──► 需求结构化 ──► 英文 query 归一化 & 子问题拆分
         ──► 多路 Qdrant 召回 + BM25 ──► 加权 RRF (0.8 / 0.2)
         ──► bge-reranker-v2-m3 精排 ──► 8 维逐格证据对比矩阵
```

- **RAG 召回与精排（M8 已上线）**：结合 `repo_summary` / README / manifest 多类型索引，子问题多路召回 + 加权 RRF + 交叉编码重排，并配备 40 条用例 LLM-as-Judge 评测体系
- **逐格证据对比**：固定 8 个维度（定位 / 技术栈 / 部署 / 能力覆盖 / 许可 / 活跃度 / 扩展性 / 风险），每个结论附段落证据，缺证据直接标注「信息不足」
- **工程与可观测性**：Spring Boot 3.5 + FastAPI / LangGraph + Next.js 16 / React 19 + shadcn/ui + Qdrant + MySQL 8 + Redis 7；SSE 流式响应、GitHub OAuth、原子配额账本、全链路 `X-Request-Id` 与 `/ops` 成本看板

| 收录仓库 | 覆盖语言 | 聚合平台 | 覆盖分类 | 对比维度 |
| :---: | :---: | :---: | :---: | :---: |
| **3,100** | **45** | **7** | **11** | **8** |

<p align="center">
  <a href="https://www.gitstars.cn/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://xxh11432.github.io/assets/images/gitstars-home.png?v=20261227" />
      <source media="(prefers-color-scheme: light)" srcset="https://xxh11432.github.io/assets/images/gitstars-home-light.png?v=20261227" />
      <img src="https://xxh11432.github.io/assets/images/gitstars-home.png?v=20261227" alt="GitStarts 首页预览：有个想法，先问一句。" width="94%" />
    </picture>
  </a>
</p>

---

### `03 /` 开源项目矩阵

| 项目 | 方向 | 核心说明 | 技术栈 | 状态 |
| :--- | :--- | :--- | :--- | :---: |
| **[GitStarts](https://github.com/xxh11432/GitStarts)** | AI · 全栈 | 开源方案语义匹配与 8 维证据对比平台，支持 `⌘K` 检索、收藏、历史与只读分享 | `Java 17` `Spring Boot 3.5` `FastAPI` `LangGraph` `Qdrant` `Next.js 16` | [已上线](https://www.gitstars.cn/) |
| **[AppGitstars](https://github.com/xxh11432/AppGitstars)** | Android | GitStars 原生 Android 客户端，支持 PKCE GitHub 登录、邮箱验证码、Keystore 加密会话、AI 流式聊天与对比分享 | `Java 17` `Material 3` `ViewBinding` `API 26+` | 阶段 16 准备 |
| **[resume-skills](https://github.com/xxh11432/resume-skills)** | Agent Skills | 面向求职的 Skill 集合：包含 `resume-master` 与 `backend` / `fullstack` / `agent` 三套模拟面试 `grilling` 技能 | `HTML` `Python` `Chrome PDF` | 活跃维护 |
| **[resume-master](https://github.com/xxh11432/resume-master)** | Agent Skill | 独立版简历撰写 Skill：材料直读建证据台账、PDF 拆图校验排版、输出恰好一页 PDF，支持三岗位变体与三套风格 | `HTML` `Python` `SKILL.md` | 活跃维护 |
| **[code-review-skill](https://github.com/xxh11432/code-review-skill)** | Agent Skill | 证据驱动的代码审查技能：Blocker/Major/Minor/Nit 分级 + 置信度 + 子代理交叉校验误报过滤 + 可选修复闭环 | `SKILL.md` `MIT` | 活跃维护 |

---

### `04 /` 技术栈

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/stack-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/stack-light.svg" />
  <img src="./assets/stack-dark.svg" alt="技术栈架构矩阵" width="100%" />
</picture>

</div>

---

### `05 /` GitHub 数据

<sub>以下统计与语言卡片由仓库内 `.github/scripts/generate_profile_svgs.py` 基于 GitHub API 生成并随仓库自托管，无第三方代理依赖（快照日期见卡片）。</sub>

<div align="center">

<table>
  <tr>
    <td width="50%" align="center">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./assets/stats-light.svg" />
        <img src="./assets/stats-dark.svg" alt="GitHub 统计卡片" width="100%" />
      </picture>
    </td>
    <td width="50%" align="center">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="./assets/langs-dark.svg" />
        <source media="(prefers-color-scheme: light)" srcset="./assets/langs-light.svg" />
        <img src="./assets/langs-dark.svg" alt="语言分布卡片" width="100%" />
      </picture>
    </td>
  </tr>
</table>

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile-3d-contrib/profile-night-green.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./profile-3d-contrib/profile-green.svg" />
  <img src="./profile-3d-contrib/profile-night-green.svg" alt="3D 贡献图" width="96%" />
</picture>

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile-snake-contrib/github-contribution-grid-snake-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./profile-snake-contrib/github-contribution-grid-snake.svg" />
  <img src="./profile-snake-contrib/github-contribution-grid-snake-dark.svg" alt="贡献贪吃蛇动画" width="96%" />
</picture>

</div>

---

<div align="center">

<sub><a href="https://xxh11432.github.io/">xxh11432.github.io</a> · <a href="https://www.gitstars.cn/">www.gitstars.cn</a> · <a href="mailto:szhxx777@163.com">szhxx777@163.com</a></sub>

</div>
