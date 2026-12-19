"""
__DATA__
@@ index.html.jinja
<p>Hello {{ name }}!</p>

@@ link.html.jinja
<p>{{ link_to('Home', '/') }}</p>

@@ layouted.html.jinja
{% do c.layout('default') %}{% do c.title('Layouted') %}<p>Content</p>

@@ layouts/default.html.jinja
<title>{{ title }}</title><body>{{ content() }}</body>

@@ child.html.jinja
{% extends "base.html.jinja" %}{% block body %}Child {% include "part.html.jinja" %}{% endblock %}

@@ base.html.jinja
<body>{% block body %}{% endblock %}</body>

@@ part.html.jinja
part

@@ broken.html.jinja
{% include "missing.html.jinja" %}

@@ helpers.html.jinja
{{ url_for('/x') }} {{ reply }} {{ c.helpers.reply.not_found is defined }}

@@ prefix.html.jinja
{{ reply.not_found is defined }}

@@ shout.txt.jinja
{{ word | shout }}

@@ trimmed.txt.jinja
{% for i in [1, 2] %}
{{ i }}
{% endfor %}

@@ other.html.j2
<p>j2 {{ name }}</p>

@@ default.html.jinja
<p>Default handler</p>
"""

import Pyjo.File
import Pyjo.Test.Pyjo

from Pyjo.Test import *
from Pyjoyment.Lite import *

import os
import tempfile


env = plugin('JinjaRenderer', template={'trim_blocks': True})
env.filters['shout'] = lambda s: f'{s.upper()}!'
plugin('JinjaRenderer', name='j2')

# Templates of files, in a directory of their own
tmp = tempfile.TemporaryDirectory()
templates = Pyjo.File.path(tmp.name)
app.renderer.paths.insert(0, templates.to_str())
templates.child('file.html.jinja').spurt(b'<p>File {{ name }}</p>')
templates.child('latin.txt.jinja').spurt('Zażółć'.encode())


@get('/', 'index')
def index(c):
    c.render(handler='jinja', name='<Joe>')


@get('/link')
def link(c):
    c.render('link', handler='jinja')


@get('/layouted')
def layouted(c):
    c.render('layouted', handler='jinja')


@get('/child')
def child(c):
    c.render('child', handler='jinja')


@get('/broken')
def broken(c):
    c.render('broken', handler='jinja')


@get('/missing')
def missing(c):
    c.render('missing', handler='jinja')


@get('/helpers')
def helpers(c):
    c.render('helpers', handler='jinja', reply='stash before helper')


@get('/prefix')
def prefix(c):
    c.render('prefix', handler='jinja')


@get('/shout')
def shout(c):
    c.render('shout', format='txt', handler='jinja', word='hey')


@get('/trimmed')
def trimmed(c):
    c.render('trimmed', format='txt', handler='jinja')


@get('/inline')
def inline(c):
    c.render(inline='<b>{{ name }}</b>', handler='jinja', name='<i>')


@get('/j2')
def j2(c):
    c.render('other', handler='j2', name='Joe')


@get('/file')
def file(c):
    c.render('file', handler='jinja', name='Joe')


@get('/latin')
def latin(c):
    c.render('latin', format='txt', handler='jinja')


@get('/default')
def default(c):
    c.render('default')


t = Pyjo.Test.Pyjo.new()

with subtest('Template of the DATA section, escaped'):
    t.get_ok('/').status_is(200).content_type_is('text/html;charset=UTF-8').content_is('<p>Hello &lt;Joe&gt;!</p>\n')

with subtest('Markup of a helper is not escaped again'):
    t.get_ok('/link').status_is(200).content_is('<p><a href="/">Home</a></p>\n')

with subtest('Layout of the stash'):
    t.get_ok('/layouted').status_is(200).content_is('<title>Layouted</title><body><p>Content</p>\n</body>\n')

with subtest('Extends and include'):
    t.get_ok('/child').status_is(200).content_is('<body>Child part\n</body>\n')

with subtest('A missing template that is included is an error'):
    t.get_ok('/broken').status_is(500).content_like(r'missing\.html\.jinja')

with subtest('A missing template is not found'):
    t.get_ok('/missing').status_is(500)

with subtest('Helpers, their prefixes, and the stash before them'):
    t.get_ok('/helpers').status_is(200).content_is('/x stash before helper True\n')
    t.get_ok('/prefix').status_is(200).content_is('True\n')

with subtest('Filter of the environment that register returns'):
    t.get_ok('/shout').status_is(200).content_is('HEY!\n')

with subtest('Options of the environment'):
    t.get_ok('/trimmed').status_is(200).content_is('1\n2\n')

with subtest('Inline template'):
    t.get_ok('/inline').status_is(200).content_is('<b>&lt;i&gt;</b>')

with subtest('Handler of another name'):
    t.get_ok('/j2').status_is(200).content_is('<p>j2 Joe</p>\n')

with subtest('Template of a file, reloaded when it changes'):
    t.get_ok('/file').status_is(200).content_is('<p>File Joe</p>')
    path = templates.child('file.html.jinja').to_str()
    templates.child('file.html.jinja').spurt(b'<p>Changed {{ name }}</p>')
    stat = os.stat(path)
    os.utime(path, (stat.st_atime, stat.st_mtime + 10))
    t.get_ok('/file').status_is(200).content_is('<p>Changed Joe</p>')

with subtest('Encoding of the renderer'):
    t.get_ok('/latin').status_is(200).content_is('Zażółć')

with subtest('Default handler'):
    app.renderer.default_handler = 'jinja'
    t.get_ok('/default').status_is(200).content_is('<p>Default handler</p>')
    app.renderer.default_handler = 'ep'

tmp.cleanup()

done_testing()
