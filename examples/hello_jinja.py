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
