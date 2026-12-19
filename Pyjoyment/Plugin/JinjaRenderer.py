"""
Pyjoyment.Plugin.JinjaRenderer - Jinja renderer plugin
======================================================
::

    # Pyjoyment
    app.plugin('JinjaRenderer')
    app.plugin('JinjaRenderer', name='j2')
    app.plugin('JinjaRenderer', template={'trim_blocks': True})

    # Pyjoyment.Lite
    plugin('JinjaRenderer')
    plugin('JinjaRenderer', name='j2')
    plugin('JinjaRenderer', template={'trim_blocks': True})

:mod:`Pyjoyment.Plugin.JinjaRenderer` is a renderer for templates of
`Jinja <https://jinja.palletsprojects.com>`_, which are files of
:attr:`Pyjoyment.Renderer.Pyjoyment_Renderer.paths` or templates of a
``DATA`` section with the extension ``jinja``, as
``templates/index.html.jinja``, and inline templates. ::

    # templates/hello.html.jinja
    <p>Hello {{ name }}!</p>

    c.render('hello', handler='jinja', name='Joe')
    c.render(inline='<p>Hello {{ name }}!</p>', handler='jinja', name='Joe')

A template gets the values of the stash as its variables, the controller as
``c``, and the helpers as functions, as a template of
:mod:`Pyjoyment.Plugin.EPRenderer` does, and a value of the stash comes before a
helper of the same name, which ``c.helpers`` still has. It escapes the values
that it interpolates, as ``ep`` does, unless they are markup, as the helpers of
:mod:`Pyjoyment.Plugin.TagHelpers` return and ``Markup`` of markupsafe is, as
both know the ``__html__`` protocol. ::

    {# "<p>Hello &lt;script&gt;!</p>" #}
    <p>Hello {{ '<script>' }}!</p>

    {# "<p><a href="/">Home</a></p>" #}
    <p>{{ link_to('Home', '/') }}</p>

A layout of the stash wraps a template, as for ``ep``, with the content of
``content()``, and the inheritance of Jinja works with the names of the files,
as ``{% extends "layouts/base.html.jinja" %}`` and
``{% include "_header.html.jinja" %}``. ::

    {# templates/index.html.jinja #}
    {% do c.layout('default') %}{% do c.title('Welcome') %}
    <p>Welcome to Pyjoyment!</p>

    {# templates/layouts/default.html.jinja #}
    <!DOCTYPE html>
    <html>
      <head><title>{{ title }}</title></head>
      <body>{{ content() }}</body>
    </html>

``{% do %}`` is the statement of the extension ``jinja2.ext.do``, which the
plugin enables, as a helper that sets a value of the stash, as ``layout`` or
``title``, returns the controller, which ``{{ }}`` would write.

The handler is ``jinja``, the extension that the documentation of Jinja
recommends, or the one of the option ``name``, as ``j2``; the plugin can be
registered once for each of them. ``default_handler`` of
:attr:`Pyjoyment.Pyjoyment_App.renderer` makes it the handler of the templates
that do not name one. ::

    app.plugin('JinjaRenderer')
    app.renderer.default_handler = 'jinja'

``register`` returns the ``jinja2.Environment`` of the handler, for its filters,
tests and globals. ::

    env = app.plugin('JinjaRenderer')
    env.filters['shout'] = lambda s: f'{s.upper()}!'

Options
-------

:mod:`Pyjoyment.Plugin.JinjaRenderer` supports the following options.

name
~~~~
::

    # Pyjoyment.Lite
    plugin('JinjaRenderer', name='j2')

Handler name, defaults to ``jinja``.

template
~~~~~~~~
::

    # Pyjoyment.Lite
    plugin('JinjaRenderer', template={'trim_blocks': True, 'lstrip_blocks': True})

Options of ``jinja2.Environment``, as ``trim_blocks``, ``autoescape`` or
``extensions``, which come after ``jinja2.ext.do``. The loader is the one of
the plugin.

See also
--------

:mod:`Pyjoyment.Plugin.EPRenderer`, :mod:`Pyjoyment`, https://pyjoyment.dev.

Classes
-------
"""

import Pyjo.File
import Pyjoyment.Plugin

from Pyjo.Util import encode, md5_sum

import importlib.metadata
import io
import os

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import jinja2


if TYPE_CHECKING:
    import Pyjoyment
    import Pyjoyment.Controller
    import Pyjoyment.Renderer


__version__ = importlib.metadata.version('Pyjoyment-Plugin-JinjaRenderer')
"""The version of the distribution, of its metadata, which the workflow Automated version sets in pyproject.toml."""


class Pyjoyment_Plugin_JinjaRenderer(Pyjoyment.Plugin.object):
    """
    :mod:`Pyjoyment.Plugin.JinjaRenderer` inherits all methods from
    :mod:`Pyjoyment.Plugin` and implements the following new ones.
    """

    def register(self, app: 'Pyjoyment.object', conf: dict[str, Any] | None = None) -> jinja2.Environment:
        """::

            env = plugin.register(Pyjoyment.new(), {'name': 'j2'})

        Register renderer in :mod:`Pyjoyment` application and return its
        ``jinja2.Environment``.
        """
        conf = conf or {}
        name: str = conf.get('name') or 'jinja'
        options: dict[str, Any] = {'autoescape': True, **(conf.get('template') or {})}
        options['extensions'] = ['jinja2.ext.do', *options.get('extensions', [])]
        options['loader'] = _Loader(app.renderer, name)
        env = jinja2.Environment(**options)

        def handler(
            renderer: 'Pyjoyment.Renderer.object',
            c: 'Pyjoyment.Controller.object',
            output: io.StringIO,
            options: dict[str, Any],
        ) -> None:
            log = c.helpers.log()

            # Inline
            if (inline := options.get('inline')) is not None:
                if not isinstance(inline, str):
                    return
                key = md5_sum(encode('UTF-8', f'{name}:{inline}'))
                if (template := renderer.cache.get(key)) is None:
                    renderer.cache.set(key, template := env.from_string(inline))
                log.trace(f'Rendering inline template "{key}"')

            # File or DATA section
            elif (file := renderer.template_name(options)) is None:
                return
            else:
                try:
                    template = env.get_template(file)
                except jinja2.TemplateNotFound as e:
                    # A template that extends or includes one that is missing fails, as an error of its own
                    if e.name != file:
                        raise
                    log.debug(f'Template "{file}" not found')
                    return
                log.trace(f'Rendering template "{file}"')

            output.write(template.render(_variables(renderer, c)))

        app.renderer.add_handler(name, handler)
        return env


# A template of the paths of the renderer, which Jinja loads again when its file changes, or of a DATA section, by its
# name with the format and the handler, as "index.html.jinja"
class _Loader(jinja2.BaseLoader):
    def __init__(self, renderer: 'Pyjoyment.Renderer.object', handler: str) -> None:
        self.renderer = renderer
        self.handler = handler

    def get_source(
        self, environment: jinja2.Environment, template: str
    ) -> tuple[str, str | None, Callable[[], bool] | None]:
        renderer = self.renderer
        parts = template.rsplit('.', 2)
        if len(parts) < 3 or parts[2] != self.handler:
            raise jinja2.TemplateNotFound(template)
        options = {'template': parts[0], 'format': parts[1], 'handler': parts[2]}

        if (path := renderer.template_path(options)) is not None:
            mtime = os.path.getmtime(path)
            source = _decode(Pyjo.File.path(path).slurp(), renderer.encoding, path)
            return source, path, lambda: os.path.exists(path) and os.path.getmtime(path) == mtime

        if (data := renderer.get_data_template(options)) is not None:
            source = _decode(data, renderer.encoding, template) if isinstance(data, bytes) else data
            return source, None, lambda: True

        raise jinja2.TemplateNotFound(template)


def _decode(data: bytes, encoding: str | None, name: str) -> str:
    if encoding is None:
        return data.decode('latin-1')
    try:
        return data.decode(encoding)
    except UnicodeDecodeError:
        raise jinja2.TemplateError(f'Template "{name}" has invalid encoding') from None


# The helpers, the prefixes of the nested ones too, as functions of the controller, the controller as "c", and the
# values of the stash, which come before the helpers, as the variables of an ep template
def _variables(renderer: 'Pyjoyment.Renderer.object', c: 'Pyjoyment.Controller.object') -> dict[str, Any]:
    helpers = c.helpers
    names = {name.split('.', 1)[0] for name in renderer.helpers}
    variables: dict[str, Any] = {name: getattr(helpers, name) for name in names if name.isidentifier()}
    variables.update((k, v) for k, v in c.stash().items() if k.isidentifier())
    variables['c'] = c
    return variables


new = Pyjoyment_Plugin_JinjaRenderer.new
object = Pyjoyment_Plugin_JinjaRenderer
JinjaRenderer = Pyjoyment_Plugin_JinjaRenderer
