# {{ cookiecutter.project_name }}

{{ cookiecutter.project_description }}

## Installation

```bash
git clone https://github.com/{{ cookiecutter.github_username }}/{{ cookiecutter.project_name }}.git
cd {{ cookiecutter.project_name }}
uv sync
```

## Usage

```bash
just run
```

## Building a standalone app

```bash
just bundle
```

The bundled application is written to `dist/{{ cookiecutter.project_name }}/`.

## Development

Run `just qa` before pushing: it formats, lints, type-checks and runs the tests.
See the [README](https://github.com/{{ cookiecutter.github_username }}/{{ cookiecutter.project_name }}#readme)
for the full command list.
