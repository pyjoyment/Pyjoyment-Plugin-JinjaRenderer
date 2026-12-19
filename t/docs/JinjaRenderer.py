import Pyjo.File
import Pyjo.Test.Pyjo
import Pyjoyment

from Pyjo.Test import *

import tempfile


# The examples of the documentation of the module, as t/docs of Pyjoyment checks the documentation of each module
def application(files):
    app = Pyjoyment.new()
    app.log.level = 'fatal'
    tmp = tempfile.TemporaryDirectory()
    templates = Pyjo.File.path(tmp.name)
    for name, content in files.items():
        templates.child(*name.split('/')).dirname().make_path()
        templates.child(*name.split('/')).spurt(content.encode())
    app.renderer.paths = [templates.to_str()]
    return app, tmp


with subtest('Synopsis'):
    app, tmp = application({})
    env = app.plugin('JinjaRenderer')
    app.plugin('JinjaRenderer', name='j2')
    app.plugin('JinjaRenderer', {'name': 'trimmed', 'template': {'trim_blocks': True}})
    ok('jinja' in app.renderer.handlers, 'handler jinja')
    ok('j2' in app.renderer.handlers, 'handler j2')
    ok(env.trim_blocks is False, 'default options')
    ok('jinja2.ext.ExprStmtExtension' in env.extensions, 'extension do')
    tmp.cleanup()

with subtest('A template and an inline template'):
    app, tmp = application({'hello.html.jinja': '<p>Hello {{ name }}!</p>'})
    app.plugin('JinjaRenderer')
    app.routes.get('/file').to(cb=lambda c: c.render('hello', handler='jinja', name='Joe'))
    app.routes.get('/inline').to(cb=lambda c: c.render(inline='<p>Hello {{ name }}!</p>', handler='jinja', name='Joe'))
    t = Pyjo.Test.Pyjo.new(app)
    t.get_ok('/file').status_is(200).content_is('<p>Hello Joe!</p>')
    t.get_ok('/inline').status_is(200).content_is('<p>Hello Joe!</p>')
    tmp.cleanup()

with subtest('Escaping and markup'):
    app, tmp = application(
        {
            'escaped.html.jinja': "<p>Hello {{ '<script>' }}!</p>",
            'markup.html.jinja': "<p>{{ link_to('Home', '/') }}</p>",
        }
    )
    app.plugin('JinjaRenderer')
    app.routes.get('/escaped').to(cb=lambda c: c.render('escaped', handler='jinja'))
    app.routes.get('/markup').to(cb=lambda c: c.render('markup', handler='jinja'))
    t = Pyjo.Test.Pyjo.new(app)
    t.get_ok('/escaped').status_is(200).content_is('<p>Hello &lt;script&gt;!</p>')
    t.get_ok('/markup').status_is(200).content_is('<p><a href="/">Home</a></p>')
    tmp.cleanup()

with subtest('Layout'):
    app, tmp = application(
        {
            'index.html.jinja': "{% do c.layout('default') %}{% do c.title('Welcome') %}\n"
            '<p>Welcome to Pyjoyment!</p>\n',
            'layouts/default.html.jinja': '<!DOCTYPE html>\n<html>\n  <head><title>{{ title }}</title></head>\n'
            '  <body>{{ content() }}</body>\n</html>\n',
        }
    )
    app.plugin('JinjaRenderer')
    app.routes.get('/').to(cb=lambda c: c.render('index', handler='jinja'))
    t = Pyjo.Test.Pyjo.new(app)
    t.get_ok('/').status_is(200).text_is('title', 'Welcome').text_is('body p', 'Welcome to Pyjoyment!')
    tmp.cleanup()

with subtest('Default handler and a filter of the environment'):
    app, tmp = application({'index.html.jinja': '{{ word | shout }}'})
    env = app.plugin('JinjaRenderer')
    app.renderer.default_handler = 'jinja'
    env.filters['shout'] = lambda s: f'{s.upper()}!'
    app.routes.get('/').to(cb=lambda c: c.render('index', word='hello'))
    t = Pyjo.Test.Pyjo.new(app)
    t.get_ok('/').status_is(200).content_is('HELLO!')
    tmp.cleanup()

done_testing()
