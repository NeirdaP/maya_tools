import inspect

filePath = inspect.getsourcefile(lambda: 0)
file     = filePath.replace('\\', '/')
spl_path = file.replace('/spl_path.py', '')
