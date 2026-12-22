# Agent Guide: Pyjoyment-Plugin-JinjaRenderer

## Overview

`Pyjoyment.Plugin.JinjaRenderer` is a renderer of Pyjoyment for the templates
of Jinja, in a distribution of its own, as Pyjoyment has no runtime
dependencies. The conventions are those of Pyjoyment: read its `AGENTS.md` in
the checkout next to this one, `../Pyjoyment/AGENTS.md`, and its skill
`distributions`. The repository is made of the ones of Pyjo-Reactor-Gevent,
whose workflows and linters it shares, and of Pyjo-AWS, whose workflow Tests
runs the tests of the distribution only, as a plugin changes nothing of the
suite of Pyjoyment, unlike a reactor.

## How it works

- `register` adds a handler of the renderer, `jinja` or the one of the option
  `name`, as `PyRenderer` adds `py`, with a `jinja2.Environment` of its own,
  which it returns, so that the plugin can be registered once for each name.
  The option `template` is the options of the environment, as the one of
  `EPRenderer` is of `Pyjo.Template`; the loader is always the one of the
  plugin, and `jinja2.ext.do` comes before the extensions of the option.
- The loader takes a name of Jinja with the format and the handler, as
  `layouts/default.html.jinja`, so that the renderer, `extends` and `include`
  name a template the same way, and splits it into the options of
  `template_path` and `get_data_template` of the renderer: a file of its paths
  first, then a template of a `DATA` section, as the renderer looks them up.
  A name of another handler is not found, so a template of `j2` does not
  include one of `jinja`. Jinja keeps the compiled templates and loads one
  again when the modification time of its file changes; a template of a `DATA`
  section never changes. An inline template is compiled once and kept in the
  cache of the renderer, by the MD5 of the handler and its text.
- The bytes of a file are decoded with `encoding` of the renderer, or as
  latin-1 without one, as `PyRenderer` does.
- A template that is not found logs it and writes nothing, so that the renderer
  tries the next handler or fails as for any handler, while a template that is
  missing in `extends` or `include` raises, as it is an error of the template
  that names it.
- The variables of a render are the helpers, the prefixes of the nested ones
  too, as functions of the controller, `getattr` of `c.helpers`, then the
  values of the stash whose keys are identifiers, which come before a helper
  of the same name, as the variables of an `ep` template do, and the
  controller as `c`. Jinja has `self` for the blocks of a template, so the
  controller is not `self`, unlike in `ep`. They are taken when the render
  starts, so a value that the template sets in the stash, as `c.title(...)`, is
  a variable of its layout, not of the template itself, as in `ep`.
- A helper that sets a value of the stash returns the controller, so a template
  calls it with `{% do %}`, which writes nothing, or `{{ }}` would write the
  controller.
- `autoescape` is on by default, for every format, as `ep` escapes. The markup
  of the helpers of Pyjoyment, `Pyjo.String.HTML`, and `Markup` of markupsafe
  have `__html__`, which the escape of each takes as it is, so neither is
  escaped twice.

## Development

The distribution depends on the release of Pyjoyment on PyPI. Its lowest
version is the one that has what the plugin uses, and only `dependencies` of
`pyproject.toml` names it. A pull request of Renovate that raises it is merged
when the plugin needs the newer release, and closed otherwise: Lock file
maintenance moves `uv.lock`, which CI tests with, to the newest release either
way. It depends on Jinja2 too. A change of Pyjoyment that is not released yet
would be its Git repository in `[tool.uv.sources]` of `pyproject.toml`, until
its release, and not a path to the checkout next to this one: uv applies the
sources of a dependency of Git, so whoever installs the plugin from Git would
get a subdirectory of this repository that does not exist. The tests lay the
checkout next to this one over it with `--with-editable`, so that they test
what is there:

```sh
mise exec -- uv sync
mise exec -- uv run --with-editable ../Pyjoyment python -m Pyjo.Prove -l -r t
```

Perl's `prove` runs them too, with `.proverc`, under `uv run`, whose `python`
is the one of the environment, where Pyjoyment and the plugin are installed:

```sh
mise exec -- uv run --with-editable ../Pyjoyment prove -r t
```

The workflow Tests runs the tests against the release of `uv.lock`, without
`--with-editable`, so that a pull request tests what an installation gets. A
dispatch with `pyjoyment-ref`, a branch, a tag or a commit of Pyjoyment,
installs its Pyjoyment of Git over it with `uv run --with`, not editable, as
an installation from Git gets it. It ends with the job `Tests`, the one check
of it that the ruleset of `main` requires, as in Pyjoyment.

Trunk checks the files with the linters of Pyjoyment, from `.trunk/trunk.yaml`:

```sh
trunk check --all
```

actionlint is the one of the maintained fork kjanat/actionlint, whose releases
continue those of rhysd/actionlint after 1.7.12, as in Pyjoyment: `downloads`
in `.trunk/trunk.yaml` replaces the URLs of the plugin with those of the fork,
whose files have the same names.

Biome formats and lints JSON, Markdown and YAML, with `biome.jsonc`, in the
place of prettier, markdownlint and yamlfmt, as in Pyjoyment, and yamllint
checks what Biome does not, as the duplicated keys. The version of Biome is
the pinned one of `.trunk/trunk.yaml`, where `!` keeps it from
`trunk upgrade`, and which Renovate bumps: the repository has no
`package.json` of its own. Renovate cannot run `biome migrate` nor
`biome format`, so the workflow Biome Migrate runs them with
`npx --yes @biomejs/biome@<version>` of that version, migrates `biome.jsonc`
and formats the files that the new version formats otherwise, which Trunk Check
would fail on, on the branch of Renovate, and commits them with the token of
the workflow, as the author that `gitIgnoredAuthors` of `.renovaterc.json`
names, so that Renovate keeps updating the branch, and starts the checks of the
commit with `workflow_dispatch`; anywhere else, a file that this Biome would
migrate or format fails the check. The token cannot change a workflow, so a
file of `.github/workflows` that the new Biome formats otherwise fails the push
of the commit, and is formatted by hand. The definition of
Biome in `.trunk/trunk.yaml` is the one of Pyjoyment, which explains why it is
not the one of the plugin of Trunk.

Its pyright needs the environment of `uv sync`, `.venv`, which `tool.pyright` of
`pyproject.toml` names, as the plugin imports Pyjoyment and Jinja; Trunk Check
of CI runs `uv sync` first. The examples, the tests and `docs/conf.py` are not
checked by pyright: for them it takes the regular package `Pyjoyment` of
Pyjoyment, which hides `Pyjoyment.Plugin.JinjaRenderer` of the checkout.

The documentation is one page, `docs/index.rst`: the docstrings of the
module, which autodoc imports, and the example from `examples/`, included,
never copied, as in Pyjoyment. Read the Docs installs it with `uv sync` of
`uv.lock` and the group `docs`, so that it builds with the versions of the
lock, as the workflow Docs does, with `-W`:

```sh
mise exec -- uv run --group docs --with-editable ../Pyjoyment sphinx-build -W --keep-going -b html docs docs/_build/html
```

`t/JinjaRenderer_lite_app.py` tests the handler with an application of
`Pyjoyment.Lite`: the templates of the `DATA` section and of files, inline
templates, the escaping and the markup of the helpers, layouts, `extends` and
`include`, the helpers and the stash, the options and the environment, a
second name, the encoding and the reload of a file that changes.
`t/docs/JinjaRenderer.py` runs the examples of the docstring of the module,
as `t/docs` of Pyjoyment does, and `t/examples.py` the example.

## Releases

The releases are those of Pyjoyment, with its workflows: a release is a tag of
the version of `pyproject.toml`, without a `v`, as `0.1.0`, which Automated
version sets with `uv version`, the components of its `--bump` from a list, as
`patch dev` or `minor rc`, or the version of `manual`, in the pull request of
the branch `automated/version`. After a release, a pre-release goes with the
release that it comes before, as PEP 440 orders `0.1.0.dev1` before `0.1.0`,
so `dev` alone after `0.1.0` fails. Automated tag tags the merge commit of
that pull request when it is merged, or with a comment `/tag` of a maintainer
on it, and starts Release on the tag. A development version, as `0.1.1.dev1`,
is not tagged. The version is static in `pyproject.toml`, as `uv version`
cannot set a dynamic one, and `__version__` of the module reads it from the
metadata of the distribution.

Each release has a milestone of GitHub named after its version, as `0.1.1`,
which holds the pull requests and the issues that go into it, so that the
milestone says what the diff and the notes of the release have. A pull
request that a maintainer or an agent opens gets the milestone of the next
release when it is opened, as `gh pr create --milestone 0.1.1`, and so does
the issue that it closes, as the change is then on its way into that
release. A pull request of Renovate, which gives none, gets the milestone of
the next release when it is merged, as an update of a dependency goes into
that release too. An issue alone waits for its triage without a milestone, and
so does a pull request of a workflow, as Automated version, whose change is
the version or the tools of the repository. After a release, its milestone
is closed, and the milestone of the next release is named after the version of
`pyproject.toml` without its pre-release, as `0.1.1` of `0.1.1.dev1`, or the
next patch release while the version is still the one released, and is
renamed when a bump changes it.

Release builds the sdist and the wheel, attests their build provenance with
`actions/attest`, and makes a draft of the GitHub release with them, whose
notes are rewritten before it is published, and an SBOM in SPDX, attested
with them. The module bundles nothing, unlike the package of Pyjoyment, whose
SBOM lists the JavaScript libraries of its package, so the SBOM is what an
installation of the wheel gets: the distribution and its dependencies, as
Pyjoyment, Jinja and MarkupSafe, at the versions of `uv.lock`, installed in a virtual
environment of their own, which Syft scans. Syft on `uv.lock` itself would
take its dependency groups too, as Sphinx, which an installation does not get.
The sdist does not carry the SBOM, as the one of Pyjoyment does, as it is made
of the wheel, which is built after the sdist.

The workflow PyPI, run manually, publishes the files of the latest published
release, or of the release of the tag of its input, on PyPI once their
attestations of Release verify, in the environment `publishing`, which waits
for an approval and takes `main` and tags only. The trusted publisher of PyPI
names `pypi.yaml` and that environment.

```sh
gh attestation verify pyjoyment_plugin_jinjarenderer-0.1.0.tar.gz -R pyjoyment/Pyjoyment-Plugin-JinjaRenderer
```
