import Pyjo.Test.Pyjo

from Pyjo.File import curfile
from Pyjo.Test import *


# The example, which README.md and the documentation include, as an application of its script
with subtest('hello_jinja.py'):
    t = Pyjo.Test.Pyjo.new(curfile().dirname().sibling('examples', 'hello_jinja.py'))
    (
        t.get_ok('/')
        .status_is(200)
        .text_is('title', 'Fruits')
        .element_count_is('li a', 3)
        .attr_is('li:nth-child(3) a', 'href', '/fruit/%3Ccherry%3E')
        .text_is('li:nth-child(3) a', '<cherry>')
    )
    t.get_ok('/fruit/apple').status_is(200).text_is('title', 'apple').text_is('p', 'apple is a fruit.')

done_testing()
