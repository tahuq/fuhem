# fuhem

fuhem checks Dockerfiles for base images without a pinned tag; this checker is one Python file with no dependencies.

Reports FROM lines whose image has no tag or uses the moving latest tag.

## Install

```sh
git clone https://github.com/tahuq/fuhem
cd fuhem
```

It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.Dockerfile
```

Pass several files at once, or `-` to read standard input. From your own code:

```python
from main import check

with open("sample.Dockerfile", encoding="utf-8") as f:
    for line, message in check(f.read()):
        print(line, message)
```

## What it checks

- A FROM image with no tag, which Docker resolves to `latest`.
- A FROM image that names the `latest` tag explicitly.
- Digest-pinned images (`@sha256:`), `scratch`, `${ARG}` images and earlier build stages are accepted.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.Dockerfile` file in this repository prints:

```text
sample.Dockerfile:4: image node has no tag (defaults to latest)
sample.Dockerfile:7: image debian:latest uses the latest tag
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when fuhem finds base images without a pinned tag in your Dockerfiles, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. fuhem only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

An image reference without a tag defaults to latest, which moves whenever the publisher pushes. Two builds of the same Dockerfile a week apart can start from different base layers. A digest pin is the only reference that can never change underneath you. Multi-stage builds refer to earlier stages by name, and those names are not registry images.

## Limitations

It does not look up registries, so it cannot tell whether a tag exists.

## License

MIT. See [LICENSE](LICENSE).
