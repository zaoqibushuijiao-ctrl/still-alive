# still-alive

**这个 GitHub 项目还活着吗？给你 0–100 分和结论。**

🌐 网页版（手机就能用）：https://zaoqibushuijiao-ctrl.github.io/still-alive/
📖 详细教程：[TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md) · English: [README.md](README.md)

你刷到一个看起来很厉害的项目，2 万 star。但上次提交是 2022 年，
Issue 堆了一堆没人回。Star 只能说明它曾经热门，不能说明它还在维护。

`still-alive` 看四个生命体征，给出确定、可解释的结论——
不用 AI 密钥、不用注册账号、纯 Python 标准库、零依赖。

    still-alive psf/black --lang zh
    still-alive https://github.com/psf/black --lang zh
    still-alive owner/repo --lang zh --format markdown
    still-alive --demo --lang zh        # 离线示例

## 看什么

| 信号 | 权重 | 为什么 |
|---|---|---|
| 最近提交新鲜度 | 50 | 最强的生命体征 |
| 最新 Release 新鲜度 | 20 | 在发版，不只是提交（没有 Release 按中性 8/20 计） |
| 未关闭 Issue 积压 | 15 | 没人回的 Issue 越少越健康 |
| Stars / Forks | 15 | 热度算数，但不是大头 |

结论五档：**还活着（alive）· 在放缓（slowing）· 休眠中（dormant）·
已停更（dead）· 已归档（archived）**。已归档直接判已归档；
超过两年没提交直接判已停更，不管曾经多热门。
每一分都来自具名信号，输出会逐条列出原因，中英文都有。

输出格式：`text`、`markdown`、`json`。

## 安装

    pipx install still-alive        # 发布到 PyPI 后
    # 或从源码装：
    git clone https://github.com/zaoqibushuijiao-ctrl/still-alive
    cd still-alive && pip install -e .

需要 Python 3.10+，零依赖。
未登录的 GitHub API 约 60 次/小时；设置 `GITHUB_TOKEN` 可提到 5000 次/小时。

## 姊妹项目

- [should-i-clone](https://zaoqibushuijiao-ctrl.github.io/should-i-clone/) — 这个仓库适合你克隆吗？
- [clone-size](https://zaoqibushuijiao-ctrl.github.io/clone-size/) — 克隆下来到底有多大？
- [api-bill](https://zaoqibushuijiao-ctrl.github.io/api-bill/) — 这个 API 要花多少钱？
- [readme-doctor](https://zaoqibushuijiao-ctrl.github.io/readme-doctor/) — 这个 README 写得怎么样？

## 参与

欢迎提 Issue 和 PR，尤其是更好的信号和评分。见 [CONTRIBUTING.md](CONTRIBUTING.md)。
跑测试：`python -m unittest discover -s tests`

## 许可证

MIT
