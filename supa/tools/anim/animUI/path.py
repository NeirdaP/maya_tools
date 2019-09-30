import inspect

filePath = inspect.getsourcefile(lambda: 0)
toto     = filePath.replace('\\', '/')
path     = toto.replace('/path.py', '')
