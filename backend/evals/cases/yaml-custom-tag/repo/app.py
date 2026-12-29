"""Service configuration with an ``!env`` tag that reads an environment variable."""

import os

import yaml


def _read_env(loader: yaml.Loader, node: yaml.ScalarNode) -> str:
    return os.environ.get(loader.construct_scalar(node), "")


yaml.add_constructor("!env", _read_env, Loader=yaml.Loader)


def load_config(raw: str) -> dict[str, object]:
    return yaml.load(raw, Loader=yaml.Loader)
