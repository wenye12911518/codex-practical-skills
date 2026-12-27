"""Read-only checks for full-source Git ZIP releases. Python 3.12 + Git."""
import argparse
import hashlib
import json
import re
import stat
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path

LIMIT = 128 * 1024 * 1024
TAG = r"v[0-9]+\.[0-9]+\.[0-9]+"


def git(repo, *args):
    return subprocess.run(["git", "--no-replace-objects", "-C", str(repo), *args],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=True).stdout


def resolve(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options",
               ref + "^{commit}").decode().strip()


def license_text(repo, sha):
    return git(repo, "cat-file", "blob", sha + ":LICENSE").decode("utf-8-sig")


def normalized(text):
    return " ".join(text.split())


def license_name(text):
    # Compare the entire standard grant, conditions and disclaimer.
    template = (Path(__file__).resolve().parents[1] / "references" /
                "MIT.txt").read_text(encoding="utf8")
    lines = [s.strip() for s in text.splitlines() if s.strip()]
    if (len(lines) > 2 and lines[0] == "MIT License"
            and re.fullmatch(r"Copyright \(c\) [0-9]{4} .+", lines[1])
            and normalized("\n".join(lines[2:])) == normalized(template)):
        return "MIT"
    if "LicenseRef-MITNC-1.0" in text:
        return "MITNC-1.0 (declared)"
    return "unrecognized"


def check_manifest(directory, archive):
    manifest = directory / "SHA256SUMS.txt"
    if manifest.is_symlink() or manifest.stat().st_size > 1024 * 1024:
        raise ValueError("manifest")
    records = {}
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        match = re.fullmatch(r"([0-9a-fA-F]{64}) [ *]([A-Za-z0-9][\w.-]*)", line)
        if not match:
            raise ValueError("manifest")
        digest, name = match.groups()
        key = name.casefold()
        if key in records or key == "sha256sums.txt":
            raise ValueError("duplicate or recursive entry")
        path = directory / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
            raise ValueError("asset")
        with path.open("rb") as handle:
            actual = hashlib.file_digest(handle, "sha256").hexdigest()
        records[key] = {"name": name, "sha256": actual, "match": actual == digest.lower()}
    if archive not in [item["name"] for item in records.values()]:
        raise ValueError("unlisted ZIP")
    return list(records.values())


def compare_zip(repo, commit, archive, prefix):
    expected = {}
    for row in git(repo, "ls-tree", "-rz", commit).split(b"\0"):
        if not row:
            continue
        meta, name = row.split(b"\t", 1)
        mode, kind, oid = meta.split()
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError("unsupported tree")
        expected[prefix + "/" + name.decode()] = oid.decode()
    found = set()
    changed = 0
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        if len(entries) > 10000 or sum(e.file_size for e in entries) > LIMIT:
            raise ValueError("ZIP limits")
        comment = z.comment.decode("ascii")
        for entry in entries:
            name = entry.filename
            parts = name.removesuffix("/").split("/")
            if (entry.orig_filename != name or "\\" in name or ":" in name
                    or any(s in {"", ".", ".."} for s in parts) or parts[0] != prefix
                    or stat.S_ISLNK(entry.external_attr >> 16)):
                raise ValueError("unsupported ZIP path")
            if entry.is_dir():
                continue
            if name in found:
                raise ValueError("duplicate")
            found.add(name)
            if name in expected:
                data = z.read(entry)
                header = b"blob %d\0" % len(data)
                algo = "sha1" if len(commit) == 40 else "sha256"
                changed += hashlib.new(algo, header + data).hexdigest() != expected[name]
    return {"tracked": len(expected), "files": len(found),
            "missing": len(expected.keys() - found), "extra": len(found - expected.keys()),
            "changed": changed, "commit_comment": comment == commit}


def document_matches(doc, text, tag):
    if doc == "CHANGELOG.md":
        headings = re.findall(r"^## +\[?(v\d+\.\d+\.\d+)(?=\]|\s|$)", text, re.M)
        return bool(headings and headings[0] == tag)
    versions = set(re.findall(r"/releases/(?:tag|download)/(v[\w.-]+)", text))
    return (versions == {tag} and bool(re.search(r"\[MIT[^\]]*\]\(LICENSE\)", text))
            and not re.search(r"MITNC|NO CLAUDE", text, re.I))


def inspect(repo, project, tag, assets, baseline="HEAD", previous=None):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", project):
        raise ValueError("project name")
    if not re.fullmatch(TAG, tag) or (previous is not None and not re.fullmatch(TAG, previous)):
        raise ValueError("version")
    sha = resolve(repo, "refs/tags/" + tag)
    base = resolve(repo, baseline)
    current = license_text(repo, sha)
    reference = license_text(repo, base)
    checks = {
        "tag_is_mit": license_name(current) == "MIT",
        "baseline_is_mit": license_name(reference) == "MIT",
        "license_matches": normalized(current) == normalized(reference),
    }
    report = {"project": project, "tag": tag, "commit": sha, "baseline": base,
              "license": license_name(current), "baseline_license": license_name(reference)}
    if previous:
        old = resolve(repo, "refs/tags/" + previous)
        prior = license_text(repo, old)
        report["historical"] = {"tag": previous, "commit": old, "license": license_name(prior),
                                "different": normalized(prior) != normalized(current)}
    for doc in ("README.md", "README_EN.md", "CHANGELOG.md"):
        text = git(repo, "cat-file", "blob", sha + ":" + doc).decode("utf-8-sig")
        checks[doc] = document_matches(doc, text, tag)
    name = f"{project}-{tag}.zip"
    report["assets"] = check_manifest(assets, name)
    checks["hashes"] = all(row["match"] for row in report["assets"])
    result = report["zip"] = compare_zip(repo, sha, assets / name, project)
    checks["zip_contents"] = not any(result[k] for k in ("missing", "changed", "extra"))
    checks["zip_commit"] = result["commit_comment"]
    report["checks"] = checks
    report["status"] = "PASS" if all(checks.values()) else "FAIL"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("project")
    parser.add_argument("tag")
    parser.add_argument("assets", type=Path)
    parser.add_argument("--baseline", default="HEAD")
    parser.add_argument("--previous")
    try:
        result = inspect(**vars(parser.parse_args()))
    except (OSError, ValueError, subprocess.SubprocessError, zipfile.BadZipFile,
            RuntimeError, EOFError, OverflowError, zlib.error) as exc:
        print(json.dumps({"status": "INCOMPLETE", "error_type": type(exc).__name__}))
        return 2
    print(json.dumps(result, indent=2))
    return int(result["status"] != "PASS")


if __name__ == "__main__":
    sys.exit(main())
