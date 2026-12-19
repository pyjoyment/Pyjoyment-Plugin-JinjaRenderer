.. automodule:: Pyjoyment.Plugin.JinjaRenderer
    :members:

.. The examples follow the API, after the docstring of the module, which ends with its classes: a section here would
   be a second title of the page, as the sections of the docstring are its own.

.. rubric:: Examples
    :heading-level: 2
    :name: examples

``examples/hello_jinja.py`` is an application of ``Pyjoyment.Lite`` whose
templates of Jinja are in its ``DATA`` section, with a layout, a loop and the
helper ``link_to``, and the default handler ``jinja``:

    .. include:: ../examples/hello_jinja.py
       :code: python

.. code-block:: console

    $ python examples/hello_jinja.py get /fruit/apple
    <!DOCTYPE html>
    <html>
      <head><title>apple</title></head>
      <body><p>apple is a fruit.</p>
    </body>
    </html>
