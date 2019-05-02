import os

resources = dict()


def register(package_name, folder):
    global resources

    if not os.path.isdir(folder):
        print "WARNING: folder %r is not valid" % folder
        return

    content = [(os.path.splitext(child)[0], os.path.join(folder, child)) for child in os.listdir(folder)]
    content = [(resource_name, path) for resource_name, path in content if os.path.isfile(path)]
    package = resources.get(package_name, dict())
    package.update(dict(content))
    resources[package_name] = package


def get_file_path(package_name, resource_name):
    package = resources.get(package_name)
    if not package:
        raise ValueError("Package %r does not exist" % package_name)
    path = package.get(resource_name)
    if not path:
        raise ValueError("Resource %r does not exist in %r" % (resources, package_name))
    return path
