"""Checks a configuration repository. Usage: check.py <allowed registry> <folder with the standard chart>

A repository belongs to a team and has one folder per application. Older repositories hold one application, without a folder.
platform.json of an application says which images it may use: {"images": "ideas-container", "source": "demo-ideas-app"}
"""
import filecmp
import json
import pathlib
import re
import subprocess
import sys

import yaml

STAGE = {"test": "dev", "uat": "staging", "prod": "prod"}
PREVIOUS = {"uat": "test", "prod": "uat"}


def run(*cmd):
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def check_images(env, images, prefix, was_in_previous):
    """was_in_previous(env, digest) tells whether main ever ran the digest in that environment."""
    errors = []
    for name, image in images.items():
        repository, _, digest = str(image).partition("@")
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            errors.append(f"{name}: image must be referenced by a sha256 digest")
        if repository != f"{prefix}-{STAGE[env]}/{name}":
            errors.append(f"{name}: repository is {repository}, expected {prefix}-{STAGE[env]}/{name}")
        if env in PREVIOUS and not was_in_previous(PREVIOUS[env], digest):
            errors.append(f"{name}: this version never ran in {PREVIOUS[env]}")
    return errors


def same_folder(a, b):
    c = filecmp.dircmp(a, b)
    return not (c.left_only or c.right_only or c.funny_files) and not filecmp.cmpfiles(a, b, c.common_files, shallow=False)[1] \
        and all(same_folder(pathlib.Path(a, d), pathlib.Path(b, d)) for d in c.common_dirs)


def ran_on_main(folder):
    return lambda env, digest: bool(digest) and digest in run(
        "git", "log", "origin/main", "-p", "--format=", "--", (folder / "envs" / env / "image.yaml").as_posix())


def applications(changed):
    """Only the changed applications, so a problem in one never blocks a fix of another. A common file concerns all."""
    root = pathlib.Path(".")
    if (root / "platform.json").exists():
        return [root]
    folders = sorted(p.parent for p in root.glob("*/platform.json"))
    names = {f.name for f in folders}
    parts = [pathlib.PurePosixPath(c).parts for c in changed]
    if any(len(p) > 1 and p[0] not in names and p[0] != ".github" for p in parts):
        return folders
    return [f for f in folders if f.name in {p[0] for p in parts}]


def check_application(folder, registry):
    errors = []
    prefix = f"{registry}/{json.loads((folder / 'platform.json').read_text())['images']}"
    base = folder / "base/values.yaml"
    if folder.name and yaml.safe_load(base.read_text())["application"] != folder.name:
        errors.append("base/values.yaml: application must be the same as the name of the folder")
    for file in sorted((folder / "envs").glob("*/image.yaml")):
        env = file.parent.name
        errors += [f"{env}: {e}" for e in check_images(env, yaml.safe_load(file.read_text())["images"], prefix, ran_on_main(folder))]
        try:
            run("helm", "template", "x", "chart", "-f", str(base), "-f", str(folder / "envs" / env / "values.yaml"), "-f", str(file))
        except subprocess.CalledProcessError as e:
            errors.append(f"{env}: the chart cannot be rendered: {' '.join(e.stderr.split())[:300]}")
    return errors


def main(registry, standard):
    errors = []
    if not same_folder("chart", standard):
        errors.append("chart/ differs from the platform standard, copy it again from platform-workflows")
    for folder in applications(run("git", "diff", "--name-only", "origin/main...HEAD").split()):
        found = check_application(folder, registry)
        print(f"{folder.name or 'application'}: {'OK' if not found else 'FAILED'}")
        errors += [f"{folder.name} {e}".strip() for e in found]
    for e in errors:
        print(f"::error::{e}")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
