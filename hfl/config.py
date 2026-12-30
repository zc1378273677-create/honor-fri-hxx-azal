"""The CLI and the Fedora backend use the same packaged resources, including in zipapp."""
from importlib.resources import files
import tomllib


ROOT = files('hfl')


def read_toml(path):
    with path.open('rb') as stream:
        return tomllib.load(stream)


def profiles():
    paths = (p for p in (ROOT / 'profiles').iterdir() if p.name.endswith('.toml'))
    return [read_toml(p) for p in sorted(paths, key=lambda p: p.name)]
