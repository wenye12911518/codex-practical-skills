# Codex Practical Skills

[![Tests](https://github.com/wenye12911518/codex-practical-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/wenye12911518/codex-practical-skills/actions/workflows/tests.yml) · [English](README_EN.md)

发布前，先验证用户解压后拿到的代码。[跨项目实测](CASE_STUDY.md)使用 [Viral Lens](https://github.com/wenye12911518/viral-lens) 和 [Scene Reel](https://github.com/wenye12911518/scene-reel) 完成打包校验，解包后 16 项测试全部通过。

## [Release Doctor](skills/release-doctor/SKILL.md) · 发布一致性检查

从 main 获取第五个技能 `$release-doctor`。v1.0.1 安装包仍含原来的四个技能。用本地 Git 仓库和已下载的正式附件核对标签、双语文档、MIT 许可、ZIP 内容和校验值。脚本只读，不执行目标代码。

[三个项目实测与复现命令](reports/v1.0.1/README.md) · [检查脚本](skills/release-doctor/scripts/doctor.py)

## 安装与本地打包

将所需的技能子目录复制到项目的 .agents/skills/ 下。完整流程使用 $github-local-rc，单项检查可选其余三个技能。

- [$github-local-rc](skills/github-local-rc/SKILL.md) 生成本地候选 ZIP、SHA-256 和解包复测目录。无需 GitHub 账号，不联网发布。

- $release-privacy 公开仓库前筛查个人信息和凭据，制作脱敏副本。
- $license-inventory 发布前核对第三方源码、素材与许可证归属。
- $release-manifest 核对待发布目录和压缩包，生成可复核的文件清单。

示例请求：请对 dist 目录执行 $release-privacy，仅输出风险类别和位置。

这些是供智能体执行的工作指引，不能保证发现所有泄露。采用 [MIT 许可证](LICENSE)。

## 一次完成本地候选打包

示例请求：用 $github-local-rc 整理当前项目，检查隐私和许可，解包复测，内部报告单独存放，不发布。

命令行示例使用 Python 3.12。在独立工作目录放置工具集副本，并在其根目录准备 stage，只放已经挑选的项目文件。清单和构建目录须为新路径。

~~~sh
python -B skills/github-local-rc/scripts/test_rc.py
python -B skills/github-local-rc/scripts/rc.py inventory stage review.json
~~~

先按[审查模板](skills/github-local-rc/references/review.md)逐项确认 review.json 和源码。清单含文件名，留在本地。内容改动后重新审查。

~~~sh
python -B skills/github-local-rc/scripts/rc.py pack stage review.json --name demo-project --out build-01
~~~

在 build-01/verify/demo-project 中运行目标项目的测试。脚本负责归档校验，人工或智能体负责许可核对、功能验收和三份内部文档。只支持单文件不超过 4 MB 的 UTF-8 文本。

## 本地命令

Python 3.12，无外部依赖。打开本工具集根目录执行。将 demo 替换为受信任的待审目录。归档须包含同名顶层文件夹，不含单独的空目录条目。

~~~sh
python skills/release-privacy/scripts/check.py demo
python skills/release-manifest/scripts/compare.py demo demo.zip
python -B -m unittest
~~~

第一条默认只输出数量、行号和类别。仅在本地添加 --show-paths 才会列出相对路径和 SHA-256，命中、目录为空或出错时退出码非零。清单可能包含敏感文件名，请留在本机。大于 4 MB、二进制及排除项须另审。第二条不解压，逐项检查路径、大小和内容哈希，无法证明来源可信。许可证核对需人工判断。参见 [来源](NOTICE.md)。

## 本地部署与配置 · 本地发布审核

[English](README_EN.md) · [安全说明](SECURITY.md) · [来源声明](NOTICE.md) · [许可](LICENSE)

候选目录 → 规则初筛 → 人工核对许可证 → ZIP 内容比对

解压后进入项目目录。脚本仅需 Python 3.12 标准库。可单独使用命令行。Skill 需要兼容的智能体，许可证判定由人负责。 建议在独立虚拟环境中运行。无需服务器、账户、API 或后台服务。.env.example 列出可选的解释器设置，程序不会自动读取文件。PowerShell 可执行 $env:PYTHONUTF8='1'。先在本地运行 python -B -m unittest，再按下列示例验证。

~~~sh
python skills/release-privacy/scripts/check.py skills
~~~

详细模式和错误信息可能含路径。扫描不覆盖所有凭据，二进制、过大文件和跳过项一律另审。只对可信目录运行。 运行结果请存到仓库外或 private/。命令行功能无需智能体。

## 版本与演示 · v1.0.1

用单文件示例核对清单、验证 ZIP 并运行解包后的代码。

[下载与校验](https://github.com/wenye12911518/codex-practical-skills/releases/tag/v1.0.1) · [MP4](https://github.com/wenye12911518/codex-practical-skills/releases/download/v1.0.1/demo.mp4) · [PNG](https://github.com/wenye12911518/codex-practical-skills/releases/download/v1.0.1/preview.png)

![用单文件示例核对清单、验证 ZIP 并运行解包后的代码。](https://github.com/wenye12911518/codex-practical-skills/releases/download/v1.0.1/preview.png)

[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)
