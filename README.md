[![Home](https://img.shields.io/badge/%F0%9F%8F%A0-Pyjoyment-02a7a0)](https://pyjoyment.dev/)
[![GitHub](https://img.shields.io/github/stars/pyjoyment/Pyjoyment-Plugin-JinjaRenderer?style=flat&label=GitHub%20%E2%AD%90&logo=github)](https://github.com/pyjoyment/Pyjoyment-Plugin-JinjaRenderer)
[![Documentation](https://img.shields.io/badge/docs-Read_the_Docs-blue?logo=readthedocs&logoColor=white)](https://pyjoyment.readthedocs.io/projects/pyjoyment-plugin-jinjarenderer/en/stable/)
[![License](https://img.shields.io/github/license/pyjoyment/Pyjoyment-Plugin-JinjaRenderer.svg)](https://github.com/pyjoyment/Pyjoyment-Plugin-JinjaRenderer/blob/main/LICENSE)
[![PyPI](https://img.shields.io/pypi/v/Pyjoyment-Plugin-JinjaRenderer?logo=pypi&logoColor=white)](https://pypi.org/project/Pyjoyment-Plugin-JinjaRenderer/)
[![Tests](https://github.com/pyjoyment/Pyjoyment-Plugin-JinjaRenderer/actions/workflows/tests.yaml/badge.svg?branch=main)](https://github.com/pyjoyment/Pyjoyment-Plugin-JinjaRenderer/actions/workflows/tests.yaml)
[![Trunk Check](https://github.com/pyjoyment/Pyjoyment-Plugin-JinjaRenderer/actions/workflows/trunk-check.yaml/badge.svg?branch=main)](https://github.com/pyjoyment/Pyjoyment-Plugin-JinjaRenderer/actions/workflows/trunk-check.yaml)

# Pyjoyment-Plugin-JinjaRenderer

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pyjoyment/Pyjoyment/main/Pyjoyment/resources/public/pyjo/logo-white-4x.png">
    <img src="https://raw.githubusercontent.com/pyjoyment/Pyjoyment/main/Pyjoyment/resources/public/pyjo/logo-black-4x.png" alt="Pyjoyment" width="322">
  </picture>
</p>

[Jinja](https://jinja.palletsprojects.com) template renderer plugin for
[Pyjoyment](https://pyjoyment.dev/).

`Pyjoyment.Plugin.JinjaRenderer` renders the templates of Jinja with the
renderer of Pyjoyment: the files of its paths and the templates of a `DATA`
section with the extension `jinja`, as `templates/index.html.jinja`, with the
values of the stash, the helpers and the layouts of Pyjoyment.

## Installation

From [PyPI](https://pypi.org/project/Pyjoyment-Plugin-JinjaRenderer/), with
[Pyjoyment](https://pypi.org/project/Pyjoyment/) and
[Jinja2](https://pypi.org/project/Jinja2/), which it depends on:

```sh
pip install Pyjoyment-Plugin-JinjaRenderer
```

or, in a project managed with [uv](https://docs.astral.sh/uv/):

```sh
uv add Pyjoyment-Plugin-JinjaRenderer
```

The development version is installed from the Git repository:

```sh
pip install git+https://github.com/pyjoyment/Pyjoyment-Plugin-JinjaRenderer
```

## Usage

```python
# Pyjoyment.Lite
plugin('JinjaRenderer')

# Pyjoyment
app.plugin('JinjaRenderer')
```

A template gets the values of the stash as its variables, the controller as
`c`, and the helpers as functions, and escapes what it interpolates, but the
markup of the helpers:

```jinja
{# templates/hello.html.jinja #}
{% do c.layout('default') %}
<p>Hello {{ name }}! {{ link_to('Home', '/') }}</p>
```

```python
c.render('hello', handler='jinja', name='Joe')
c.render(inline='<p>Hello {{ name }}!</p>', handler='jinja', name='Joe')
```

The handler is `jinja`, or another one, as `j2`, with the option `name`, and
the options of `jinja2.Environment` are the option `template`. The plugin
returns the environment, for its filters and globals, and `default_handler`
makes it the handler of the templates that do not name one:

```python
env = app.plugin('JinjaRenderer', template={'trim_blocks': True})
env.filters['shout'] = lambda s: f'{s.upper()}!'
app.plugin('JinjaRenderer', name='j2')
app.renderer.default_handler = 'jinja'
```

## Examples

`examples/hello_jinja.py` is an application of `Pyjoyment.Lite` whose
templates of Jinja are in its `DATA` section, with a layout, a loop and the
helper `link_to`:

```python
"""
__DATA__
@@ index.html.jinja
{% do c.layout('default') %}{% do c.title('Fruits') %}
<ul>
{% for fruit in fruits %}
  <li>{{ link_to(fruit, 'fruit', {'name': fruit}) }}</li>
{% endfor %}
</ul>

@@ fruit.html.jinja
{% do c.layout('default') %}{% do c.title(name) %}
<p>{{ name }} is a fruit.</p>

@@ layouts/default.html.jinja
<!DOCTYPE html>
<html>
  <head><title>{{ title }}</title></head>
  <body>{{ content() }}</body>
</html>
"""

from Pyjoyment.Lite import *


# The templates of Jinja of the DATA section, the default ones of the application
plugin('JinjaRenderer', template={'trim_blocks': True, 'lstrip_blocks': True})
app.renderer.default_handler = 'jinja'


@get('/', 'index')
def index(c):
    c.render(fruits=['apple', 'banana', '<cherry>'])


@get('/fruit/<name>', 'fruit')
def fruit(c):
    c.render()


app.start()
```

```console
$ python examples/hello_jinja.py get /fruit/apple
<!DOCTYPE html>
<html>
  <head><title>apple</title></head>
  <body><p>apple is a fruit.</p>
</body>
</html>
```

## Documentation

The API of the module and the examples are on
[Read the Docs](https://pyjoyment.readthedocs.io/projects/pyjoyment-plugin-jinjarenderer/en/stable/).

## Status

A plugin of Pyjoyment in a distribution of its own, as it depends on Jinja,
where Pyjoyment has no runtime dependencies.
