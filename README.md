# Maintainer Lens

A zero-dependency checker for open-source maintainer basics. Point it at a
local repository and it tells you which of the usual pieces are present —
README, license, contribution guide, security policy, issue and pull
request templates, CI, tests, changelog — with a score and a concrete next
step for every gap.

一个零依赖的开源仓库自检小工具：指向本地仓库目录，就能看出 README、许可证、
贡献指南、安全策略、Issue/PR 模板、CI、测试、更新日志这些维护者基本功缺了
哪样，并给出分数和补齐建议。

## Quick start

Requires Python 3.10+. No installation, no dependencies:

```bash
python3 maintainer_lens.py /path/to/your/repo
```

Example output:

```text
Maintainer Lens: /path/to/your/repo
Score: 65/100 (65%) - getting there

[ok ] README (20 pts)
[ok ] License (15 pts)
[MISS] Security policy (10 pts)
       -> Add SECURITY.md telling reporters how to disclose
          vulnerabilities privately.
...
```

## Options

- `--json` — print the report as JSON, for scripts and dashboards.
- `--min-score N` — exit non-zero when the percent score is below `N`,
  so it can gate a CI job:

```bash
python3 maintainer_lens.py . --min-score 80
```

## What it checks

| Check | Points |
| --- | ---: |
| README | 20 |
| License | 15 |
| Contribution guide | 10 |
| Code of conduct | 5 |
| Security policy | 10 |
| Issue templates | 10 |
| Pull request template | 5 |
| CI workflow | 10 |
| Tests | 10 |
| Changelog | 5 |

It only looks at file presence — it never reads your code, never touches
the network, and never modifies the repository it checks.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Bug reports and ideas are welcome
through the issue templates.

## License

[MIT](LICENSE)
