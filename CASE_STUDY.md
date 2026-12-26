# Release check · 跨项目发布验证

[Codex Practical Skills](https://github.com/wenye12911518/codex-practical-skills/tree/b87fd35cfea82b80b7dfda9c6f6854e5aec6c45b) packaged two projects maintained by the same account. The commands below use fixed source revisions and fictional data. Only aggregate results are shared. Keep review manifests local.

使用同一维护者的两个项目验证打包、解包和数据交接。下表为本地运行结果，基于固定版本和虚构数据。请在本地核对清单，不要上传内部报告。

| Source / 源码 | ZIP files / 包内文件 | Tests after extraction / 解包测试 |
| --- | ---: | ---: |
| [Viral Lens](https://github.com/wenye12911518/viral-lens/tree/99525d3e2c1ccbf9e69d87bb822a8e6326fc04f6) | 12 | 10 passed |
| [Scene Reel](https://github.com/wenye12911518/scene-reel/tree/9c43c30c45c5cde601b5835017551a84ac89cdb7) | 13 | 6 passed |

## 1. Inventory / 核对清单

Run in a fresh directory using Bash, Git, tar, Python 3.12 and FFmpeg with libx264. Use an isolated Python environment. Review the pinned scripts before running them.

在新目录运行，使用独立 Python 环境。先检查固定版本的脚本，再查看两个 JSON 清单、代码、许可证和依赖声明。

~~~bash
set -eu
base=https://github.com/wenye12911518
git clone "$base/codex-practical-skills.git" tools
git -C tools checkout --detach b87fd35cfea82b80b7dfda9c6f6854e5aec6c45b
git clone "$base/viral-lens.git" viral-lens
git clone "$base/scene-reel.git" scene-reel
git -C viral-lens checkout --detach 99525d3e2c1ccbf9e69d87bb822a8e6326fc04f6
git -C scene-reel checkout --detach 9c43c30c45c5cde601b5835017551a84ac89cdb7
rc=tools/skills/github-local-rc/scripts/rc.py
for n in viral-lens scene-reel; do
  mkdir "stage-$n"
  git -C "$n" archive HEAD -o "../$n.tar"
  tar -xf "$n.tar" -C "stage-$n"
  python -B "$rc" inventory "stage-$n" "$n.json"
done
~~~

## 2. Pack and retest / 打包复测

Continue in the same shell after review. If any staged file changes, review a fresh inventory first. Automated checks cannot establish licensing rights or catch every secret.

复核后在同一终端继续。若文件改变，需重新生成和审核清单。自动检查不能替代授权审核，也无法发现所有敏感信息。

~~~bash
for n in viral-lens scene-reel; do
  python -B "$rc" pack "stage-$n" "$n.json" --name "$n" --out "build-$n"
done
lens=build-viral-lens/verify/viral-lens
reel=build-scene-reel/verify/scene-reel
python -m pip install -r "$reel/requirements.txt"
(cd "$lens" && python -B -m unittest)
(cd "$reel" && python -B -m unittest)
python -B "$lens/lens.py" "$lens/demo.csv" analysis
python -B "$reel/reel.py" analysis/story.json vertical --font msyh.ttc
~~~

Replace msyh.ttc with a licensed Chinese font path if needed. The sixth record has 820 views, 8.2 times its historical median, and 41 saves (5%). The local render produced a 4-second 540×960 H.264 video at 24 fps, subtitles and a preview.

按需替换为有权使用的中文字体路径。示例第六条有 820 次播放，是历史中位数的 8.2 倍。41 次收藏对应 5% 收藏率。实测输出 4 秒竖屏视频、字幕和预览图。
