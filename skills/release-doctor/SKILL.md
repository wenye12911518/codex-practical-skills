---
name: release-doctor
description: Compare a tagged Git source release with its ZIP, SHA256SUMS.txt, bilingual README links, changelog and MIT license. Use for release drift checks, including 发布版本、文档、许可证及附件一致性核验. Read-only, for full-source archives.
---

# Release Doctor

Use Python 3.12 and Git with a trusted local clone. Accept a project name, an exact vX.Y.Z tag and a dedicated directory containing the published PROJECT-TAG.zip, SHA256SUMS.txt and all listed files. Do not substitute GitHub's automatic source downloads. Confirm the release URL and Latest status separately if requested.

From this skill directory run

~~~sh
python -B scripts/doctor.py REPO PROJECT TAG ASSETS --baseline COMMIT
~~~

Use a full commit ID for a reproducible comparison. Omit --baseline to compare the root license with the local committed HEAD. Add --previous vX.Y.Z for a historical root-license comparison only. Missing refs require a complete clone. No uncommitted files, credentials, remote writes, extraction or execution of the target project are needed.

Interpret stdout as JSON. Exit 0 means the checks passed, 1 means a mismatch, 2 means incomplete or unsupported input. On exit 2 check refs, file layout, archive limits and availability before drawing conclusions. Only disclose reviewed public results.

- This profile expects the MIT template in references/MIT.txt with a single copyright line, README.md and README_EN.md linking LICENSE and the tag, and the first version heading in CHANGELOG.md matching the tag. Nonstandard wording needs manual review.
- The ZIP must have one project prefix, a Git commit comment and the same regular files as the tag. File content is checked against Git blob IDs. Export substitutions, LFS, submodules and symlinks are outside scope. Limit each asset and total uncompressed ZIP data to 128 MiB and 10,000 entries.
- A matching checksum verifies agreement with the supplied manifest. It does not authenticate the publisher. Check expected attachment names separately. Review third-party licenses, legal rights and program behavior independently.
- Report the baseline and tag SHAs, each failed check and the historical comparison separately. A newer HEAD or an older license alone does not fail a release. Do not move tags, publish or change licenses as part of inspection.
