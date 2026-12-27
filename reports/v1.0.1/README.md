# Release Doctor · Three public releases / 三个项目的发布核验

Snapshot on 2026-12-27 UTC. All three GitHub Latest links resolved to v1.0.1. We downloaded each custom ZIP, demo.mp4, preview.png and SHA256SUMS.txt. The results below cover releases maintained by the same account. This is a maintainer check, not an external audit or evidence of third-party adoption.

本次对照发布时的 Git 标签和检查前的 main 提交。三份 ZIP 共 74 个文件，未发现缺失、多出或内容不同的文件。9 个附件的 SHA-256 与清单相符。各项目 v1.0.0 的根许可证均声明 MITNC-1.0，v1.0.1 为 MIT。旧版只比较标签中的 LICENSE，未检查旧版附件。

| Release | Commit | Files | Missing / extra / changed | SHA-256 matches | Result |
| --- | --- | ---: | --- | --- | --- |
| [codex-practical-skills](https://github.com/wenye12911518/codex-practical-skills/releases/tag/v1.0.1) | [4a9ab267](https://github.com/wenye12911518/codex-practical-skills/commit/4a9ab2671a9d7a704cde651917364ba68dae6710) | 32 | 0 / 0 / 0 | 3/3 | [PASS](codex-practical-skills.json) |
| [viral-lens](https://github.com/wenye12911518/viral-lens/releases/tag/v1.0.1) | [77ba12a3](https://github.com/wenye12911518/viral-lens/commit/77ba12a3bdba096aa7fa5184973d7ab9a0b7c591) | 21 | 0 / 0 / 0 | 3/3 | [PASS](viral-lens.json) |
| [scene-reel](https://github.com/wenye12911518/scene-reel/releases/tag/v1.0.1) | [810a58d5](https://github.com/wenye12911518/scene-reel/commit/810a58d5b03a7d77265d2542a52270a79ac56eff) | 21 | 0 / 0 / 0 | 3/3 | [PASS](scene-reel.json) |

The JSON links include full commit IDs, previous license declarations, individual checks and recomputed digests. The tool compares regular file bytes against Git blobs, the Git ZIP comment against the tag commit, and the tagged LICENSE against the recorded baseline and MIT template. It also checks the two README release links and MIT labels, and the first version heading in CHANGELOG.md.

The release and baseline commits were identical at capture. This report and Release Doctor were added to main afterwards. The v1.0.1 ZIP of Codex Practical Skills does not include this new skill.

## Reproduce / 复现

Run from a clean checkout of this report's revision, using Python 3.12, Git, Bash and curl. The loop fetches only public repositories and release files. No downloaded project code is executed.

在工具集根目录运行。脚本新建临时目录，下载三个公开项目及各自的发布附件。比较 JSON 中的提交和校验值，下载失败或结果不完整时请勿判为通过。

~~~bash
set -eu
work=$(mktemp -d)
doctor=skills/release-doctor/scripts/doctor.py
for n in codex-practical-skills viral-lens scene-reel; do
  url=https://github.com/wenye12911518/$n
  dest="$work/$n"
  git clone -q --no-checkout "$url.git" "$dest"
  mkdir "$dest/assets"
  for file in "$n-v1.0.1.zip" SHA256SUMS.txt preview.png demo.mp4; do
    curl -fsSL "$url/releases/download/v1.0.1/$file" -o "$dest/assets/$file"
  done
  commit=$(python -c 'import json,sys; print(json.load(open(sys.argv[1]))["baseline"])' "reports/v1.0.1/$n.json")
  python -B "$doctor" "$dest" "$n" v1.0.1 "$dest/assets" --baseline "$commit" --previous v1.0.0
done
~~~

## Limits / 边界

A pass covers the stated file and documentation checks. It does not establish legal rights, publisher identity or runtime behavior. The demo and preview checks cover digests only. GitHub's automatic archives are excluded.

通过表示上述文件与文档检查一致。演示视频和预览图仅核验散列值，未验证作者身份、法律权属或程序运行效果。GitHub 自动生成的源码包不在范围内。
