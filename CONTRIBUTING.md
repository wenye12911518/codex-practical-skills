# Contributing to Codex Practical Skills / 贡献指南

Search [Issues](https://github.com/wenye12911518/codex-practical-skills/issues) before opening a report. Include manifest differences or a skipped file category. Use synthetic data only. See [SECURITY.md](SECURITY.md) for sensitive reports.

反馈前先搜索已有问题。请提供清单差异或被跳过的文件类别。只用虚构数据，敏感问题参阅安全说明。

## Local checks / 本地验证

Use an isolated Python 3.12 environment in the project root. 
在仓库根目录运行，重复试验时用新的输出目录。

~~~sh
python -B -m unittest -v
python -B skills/github-local-rc/scripts/test_rc.py
~~~

Check a one-file release, verify its ZIP and run the extracted Python file. 用单文件示例核对清单、验证 ZIP 并运行解包后的代码。

Fork the project and work on a topic branch. Add a regression test for changed behavior. Submit one focused pull request with commands, expected output and actual results. Update both READMEs for user-visible changes. Keep local reports and generated media out of commits.

从个人分支发起单一主题的 PR。行为改变需补回归测试，列出命令和实际结果，用户可见变化请同步中英文说明。不要提交本地报告和生成文件。
