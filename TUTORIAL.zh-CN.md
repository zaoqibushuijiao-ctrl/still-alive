# still-alive 中文教程

`still-alive` 回答一个问题：**这个 GitHub 项目还活着吗？**
它看最近提交、最新 Release、未关闭 Issue、Stars/Forks 四个信号，
给出 0–100 分、五档结论和逐条原因。评分是确定性的——同样的输入永远同样的输出，
每一分都能说清来历。

## 一、网页版用法（手机推荐）

打开 https://zaoqibushuijiao-ctrl.github.io/still-alive/ ，

1. 在输入框粘贴仓库链接（如 `https://github.com/psf/black`），
   或直接输入 `owner/repo`（如 `psf/black`）。
2. 点「查一下」，等一两秒就能看到分数、结论和原因列表。
3. 不确定长什么样？点「先看离线示例」，用的是虚构示例数据，不联网。

网页版是纯前端页面，直接调用 GitHub 公开 API，不收集你的任何数据。
评分逻辑和命令行版完全一致。

## 二、安装命令行版

需要 Python 3.10 或更高版本，零第三方依赖。

从源码安装（当前方式）：

    git clone https://github.com/zaoqibushuijiao-ctrl/still-alive
    cd still-alive
    pip install -e .

装好后就有 `still-alive` 命令。也可以不安装，直接在项目目录里跑：

    python3 -m still_alive --demo --lang zh

## 三、基本用法

    # 查一个仓库（中文输出）
    still-alive psf/black --lang zh

    # 也可以粘贴完整链接，包括子页面链接
    still-alive https://github.com/psf/black/issues --lang zh

    # 英文输出（默认）
    still-alive psf/black

    # Markdown 报告，适合贴到笔记 / Issue 里
    still-alive psf/black --lang zh --format markdown

    # JSON，适合脚本处理
    still-alive psf/black --format json

    # 离线示例，不联网
    still-alive --demo --lang zh

参数一览：

| 参数 | 说明 |
|---|---|
| `repo` | `owner/repo`、完整 GitHub 链接，或 `git@github.com:owner/repo.git` |
| `--lang zh\|en` | 输出语言，默认 `en` |
| `--format text\|markdown\|json` | 输出格式，默认 `text` |
| `--demo` | 用虚构示例数据离线演示 |

示例报告见 [examples/sample-report.md](examples/sample-report.md)。

## 四、评分与结论说明

总分 100，由四部分组成：

| 信号 | 满分 | 怎么算 |
|---|---|---|
| 最近提交新鲜度 | 50 | 7 天内 50 分，30 天内 45，90 天内 38，半年内 30，一年内 20，两年内 10，三年内 5，更久 0 |
| 最新 Release 新鲜度 | 20 | 30 天内 20 分，90 天内 17，半年内 13，一年内 9，两年内 4，更久 0；**没有 Release 按中性 8 分计**（很多健康项目只靠提交发布） |
| 未关闭 Issue 积压 | 15 | 0 个 15 分，≤10 个 13，≤50 个 11，≤200 个 8，≤1000 个 4，更多 2 |
| Stars / Forks 热度 | 15 | Stars 最高 10 分（≥1 万满分），Forks 最高 5 分（≥1000 满分），按数量级给分 |

结论五档：

| 结论 | 含义 | 判定 |
|---|---|---|
| 还活着 `alive` | 在积极维护，放心用 | ≥70 分且半年内有提交 |
| 在放缓 `slowing` | 还在动，但节奏慢了 | ≥45 分且一年内有提交 |
| 休眠中 `dormant` | 很久没动静，可能还会醒 | ≥25 分 |
| 已停更 `dead` | 基本没人管了 | <25 分，或**超过两年没提交**（无论多热门） |
| 已归档 `archived` | 作者亲手封存 | 仓库被 archived，分数封顶 10 |

注意：分数是参考，不是判决。一个「休眠」的成熟小工具可能只是因为它已经写完了、
不需要再改；一个「还活着」的项目也可能方向不适合你。结合原因列表一起看。

## 五、API 限流

数据来自 GitHub 公开 API，每次查询发 2 个请求（仓库信息 + 最新 Release）。

- **未登录**：约 60 次请求/小时（按 IP 计），也就是大约能查 30 个仓库/小时。
  网页版走的就是这个额度，日常够用。
- **命令行版**可以设置环境变量 `GITHUB_TOKEN` 把额度提到 5000 次/小时：

      export GITHUB_TOKEN=你的token
      still-alive psf/black --lang zh

  Token 在 GitHub 设置 → Developer settings → Personal access tokens 里创建，
  只读公开仓库不需要勾任何权限。**不要把 token 发给任何人或贴到公开地方。**

被限流时工具会明确告诉你，而不是假装查到了数据。

## 六、常见问题

**Q：提示「找不到这个仓库」？**
检查拼写；私有仓库用未登录方式查不到，需要配有权限的 `GITHUB_TOKEN`。

**Q：为什么一个很热门的项目被判「已停更」？**
超过两年没有提交就直接判停更——热度分最高只有 15 分，救不回来。
这正是这个工具的观点：star 是历史，提交才是现在。

**Q：项目没有 Release 会被扣很多分吗？**
不会。没有 Release 按 8/20 中性计分，不会因为「不发版」被误判为死亡。

**Q：`pushed_at` 是什么？会不会被刷？**
它是仓库任何分支最近一次推送的时间。作者推个空提交确实能刷，
所以请结合 Release 和 Issue 一起看——工具把四项都列出来就是这个用意。

**Q：能批量查一串仓库吗？**
当前版本一次查一个。JSON 输出就是为脚本准备的，可以自己循环调用；
批量模式在路线图上，欢迎提 Issue 催更或直接 PR。

**Q：网页版和命令行版结果会不一样吗？**
不会，评分逻辑逐行对应。唯一差别是网页版没有 token、额度更低。

## 相关链接

- 网页版：https://zaoqibushuijiao-ctrl.github.io/still-alive/
- GitHub 仓库：https://github.com/zaoqibushuijiao-ctrl/still-alive
- 姊妹项目：[should-i-clone](https://zaoqibushuijiao-ctrl.github.io/should-i-clone/) ·
  [clone-size](https://zaoqibushuijiao-ctrl.github.io/clone-size/) ·
  [api-bill](https://zaoqibushuijiao-ctrl.github.io/api-bill/) ·
  [readme-doctor](https://zaoqibushuijiao-ctrl.github.io/readme-doctor/)
