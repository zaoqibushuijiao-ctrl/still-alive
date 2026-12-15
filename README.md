# still-alive

**Is this GitHub project still alive? A 0–100 liveness score with reasons.**

🌐 Web version (works on your phone): https://zaoqibushuijiao-ctrl.github.io/still-alive/
📖 Chinese tutorial: [TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md) · 中文 README: [README.zh-CN.md](README.zh-CN.md)

You found a promising library. It has 20k stars. But the last commit was
in 2022, the issues are piling up, and nobody answers. Stars tell you a
project *was* popular — not whether it is still maintained.

`still-alive` checks the signs of life and gives a deterministic,
explainable verdict — no AI key, no account, standard-library-only Python.

    still-alive psf/black
    still-alive https://github.com/psf/black --lang zh
    still-alive owner/repo --format markdown
    still-alive --demo --lang zh        # offline sample

## What it checks

| Signal | Weight | Why |
|---|---|---|
| Last push freshness | 50 | The strongest sign of life |
| Latest release freshness | 20 | Shipping, not just committing (no releases = neutral 8/20) |
| Open-issue backlog | 15 | Fewer unanswered issues = healthier |
| Stars / forks | 15 | Popularity still counts, just not most |

Verdicts: **alive** · **slowing** · **dormant** · **dead** · **archived**.
An archived repo is always `archived`; no push in over two years is always
`dead`, however famous the project once was. Every point comes from a named
signal, and the output lists the reasons in Chinese or English.

Output formats: `text`, `markdown`, `json`.

## Install

    pipx install still-alive        # once published to PyPI
    # or from source:
    git clone https://github.com/zaoqibushuijiao-ctrl/still-alive
    cd still-alive && pip install -e .

Requires Python 3.10+. No dependencies.
Unauthenticated GitHub API allows ~60 requests/hour; set `GITHUB_TOKEN`
to raise it to 5,000/hour.

## Sister projects

- [should-i-clone](https://zaoqibushuijiao-ctrl.github.io/should-i-clone/) — should YOU clone this repo?
- [clone-size](https://zaoqibushuijiao-ctrl.github.io/clone-size/) — how big is the download, really?
- [api-bill](https://zaoqibushuijiao-ctrl.github.io/api-bill/) — what will this API cost you?
- [readme-doctor](https://zaoqibushuijiao-ctrl.github.io/readme-doctor/) — is this README doing its job?

## Contributing

Issues and PRs welcome — especially better signals and scoring.
See [CONTRIBUTING.md](CONTRIBUTING.md).
Run tests with: `python -m unittest discover -s tests`

## License

MIT
