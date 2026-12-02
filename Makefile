builddist:
	python setup.py check
	python setup.py sdist
	python setup.py bdist_wheel --universal

install:
	pip install .

twine:
	twine upload dist/cli_monarch*

uninstall:
	pip uninstall cli-monarch

clean:
	rm -fR build dist cli_monarch.egg-info monarchmoney/__pycache__
