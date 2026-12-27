# codex-practical-skills

[![Tests](https://github.com/wenye12911518/codex-practical-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/wenye12911518/codex-practical-skills/actions/workflows/tests.yml) · [中文](README.md)

Check a release before publishing it. [See the worked example](CASE_STUDY.md) with [Viral Lens](https://github.com/wenye12911518/viral-lens) and [Scene Reel](https://github.com/wenye12911518/scene-reel). Both archives passed verification and all 16 tests passed after extraction.

Review release folders, inventory licenses and compare a ZIP with its source.

Local folder → pattern checks → human review → ZIP verification

## Five skills on main

[Release Doctor](skills/release-doctor/SKILL.md) compares a full-source release ZIP against its Git tag, checks bilingual release links and MIT license consistency, and verifies the supplied checksum list. Run it offline using Python 3.12 and Git. The v1.0.1 download still contains the original four skills.

[Reproduce the three-project check](reports/v1.0.1/README.md) · [Python entry point](skills/release-doctor/scripts/doctor.py)

## Local packaging

Use github-local-rc for the full local workflow, or release-privacy, license-inventory and release-manifest separately. No remote release is created. In an isolated working copy, prepare a stage folder of selected UTF-8 files up to 4 MB each. Use fresh manifest and output paths.

~~~sh
python -B skills/github-local-rc/scripts/test_rc.py
python -B skills/github-local-rc/scripts/rc.py inventory stage review.json
~~~

Review every path, hash, license and file before packing. Keep the manifest private.

~~~sh
python -B skills/github-local-rc/scripts/rc.py pack stage review.json --name demo-project --out build-01
~~~

Run project tests in build-01/verify/demo-project. Functional testing and internal reports require the operator or agent. See the [review guide](skills/github-local-rc/references/review.md).

## Local setup

Extract the archive, enter the project folder and use an isolated Python environment. Python 3.12 standard library only. Copy the desired skill folders into .agents/skills for an optional compatible agent. Run the scanner from this folder. Exit zero indicates no flags in a nonempty scan. Use --show-paths only in private. Run python skills/release-manifest/scripts/compare.py demo demo.zip against a trusted folder and a ZIP rooted at demo without explicit directory entries. The license skill guides manual review. No automatic legal judgment is provided.

~~~sh
python skills/release-privacy/scripts/check.py skills
python -B -m unittest
~~~

No account, service, API key or cloud assistant is required for the CLI. Optional Python settings in .env.example must be set in the shell. The application does not load dotenv files. Keep private data outside the repository. Detailed mode and errors may disclose paths. Review excluded, binary and oversized files separately. Scan trusted local folders only.

Original work is under the [MIT License](LICENSE). See [credits](NOTICE.md), [security](SECURITY.md) and [Chinese documentation](README.md).

## Release and demo · v1.0.1

Check a one-file release, verify its ZIP and run the extracted Python file.

[Downloads and checksums](https://github.com/wenye12911518/codex-practical-skills/releases/tag/v1.0.1) · [MP4](https://github.com/wenye12911518/codex-practical-skills/releases/download/v1.0.1/demo.mp4) · [PNG](https://github.com/wenye12911518/codex-practical-skills/releases/download/v1.0.1/preview.png)

![Check a one-file release, verify its ZIP and run the extracted Python file.](https://github.com/wenye12911518/codex-practical-skills/releases/download/v1.0.1/preview.png)

[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)
