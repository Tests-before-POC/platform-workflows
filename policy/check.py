"""Checks a configuration repository. Usage: check.py <allowed registry> <folder with the standard chart>

platform.json in the repository says which images it may use: {"images": "ideas-container", "source": "demo-ideas-app"}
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


def ran_on_main(env, digest):
    return bool(digest) and digest in run("git", "log", "origin/main", "-p", "--format=", "--", f"envs/{env}/image.yaml")


def main(registry, standard):
    errors = []
    if not same_folder("chart", standard):
        errors.append("chart/ differs from the platform standard, copy it again from platform-workflows")
    prefix = f"{registry}/{json.loads(pathlib.Path('platform.json').read_text())['images']}"
    for file in sorted(pathlib.Path("envs").glob("*/image.yaml")):
        env = file.parent.name
        found = check_images(env, yaml.safe_load(file.read_text())["images"], prefix, ran_on_main)
        run("helm", "template", "x", "chart", "-f", "base/values.yaml", "-f", f"envs/{env}/values.yaml", "-f", str(file))
        print(f"{env}: {'OK' if not found else 'FAILED'}")
        errors += [f"{env}: {e}" for e in found]
    for e in errors:
        print(f"::error::{e}")
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
