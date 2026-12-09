"""Verify wheel and sdist metadata. Run after building, in the environment with the build tool installed."""

import argparse
import re
import tarfile
import tomllib
import zipfile
from email.parser import BytesParser
from pathlib import Path, PurePosixPath

from packaging.utils import canonicalize_name
from packaging.version import Version


def metadata_field(contents, expected_name, expected_license):
    metadata = BytesParser().parsebytes(contents)

    def field(name):
        values = metadata.get_all(name, [])
        if len(values) != 1 or not values[0].strip():
            raise ValueError(f"expected exactly one nonempty {name} field")
        return values[0].strip()

    if canonicalize_name(field("Name")) != canonicalize_name(expected_name):
        raise ValueError(f"package name {field('Name')!r} does not match {expected_name!r}")
    if expected_license is not None and field("License-Expression") != expected_license:
        raise ValueError(f"expected License-Expression {expected_license!r}")
    return Version(field("Version"))


def read_wheel(path):
    with zipfile.ZipFile(path) as archive:
        matches = [
            name for name in archive.namelist()
            if re.fullmatch(r"[^/]+\.dist-info/METADATA", name)
        ]
        if len(matches) != 1:
            raise ValueError("expected exactly one .dist-info/METADATA")
        return archive.read(matches[0])


def read_sdist(path):
    with tarfile.open(path, "r:gz") as archive:
        matches = [
            member for member in archive.getmembers()
            if member.isfile()
            and len(PurePosixPath(member.name).parts) == 2
            and PurePosixPath(member.name).name == "PKG-INFO"
        ]
        if len(matches) != 1:
            raise ValueError("expected exactly one top-level PKG-INFO")
        with archive.extractfile(matches[0]) as metadata:
            return metadata.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path("dist"))
    parser.add_argument("--tag", help="release tag, e.g. v1.2.3")
    parser.add_argument("--license-expression", help="also require this license expression")
    args = parser.parse_args()

    try:
        project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))["project"]
        source_version = Version(project["version"]) if "version" in project else None
        tag_version = Version(args.tag.removeprefix("v")) if args.tag is not None else None
        if source_version is not None and tag_version is not None and source_version != tag_version:
            raise ValueError(f"release tag {args.tag!r} disagrees with pyproject.toml ({source_version})")
        expected = tag_version or source_version
        wheel_version = None
        checked = []
        for pattern, reader in (("*.whl", read_wheel), ("*.tar.gz", read_sdist)):
            paths = sorted(args.directory.glob(pattern))
            if len(paths) != 1:
                raise ValueError(f"expected one {pattern} in {args.directory}, found {len(paths)}")
            path = paths[0]
            try:
                actual = metadata_field(reader(path), project["name"], args.license_expression)
                reference = expected if expected is not None else wheel_version
                if reference is not None and actual != reference:
                    raise ValueError(f"version {actual} does not match expected {reference}")
            except (OSError, EOFError, ValueError, tarfile.TarError, zipfile.BadZipFile) as error:
                raise ValueError(f"{path.name}: {error}") from error
            if wheel_version is None:
                wheel_version = actual
            checked.append(path.name)
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")

    print(f"Verified package version {wheel_version}: {', '.join(checked)}")


if __name__ == "__main__":
    main()
