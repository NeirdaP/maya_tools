import os

resources = dict()


def register(package_name, folder):
    global resources

    if not os.path.isdir(folder):
        print "WARNING: folder %r is not valid" % folder
        return

    content = [(
        os.path.splitext(child)[0],
        os.path.join(folder, child)) for child in os.listdir(folder)]
    result = []
    for resource_name, path in content:
        if os.path.isfile(path):
            lowered = path.lower()
            for ext in ['.png', '.jpg', '.jpeg', '.gif', '.tiff', '.svg']:
                if lowered.endswith(ext):
                    result.append((resource_name, path))
                    break
    package = resources.get(package_name, dict())
    package.update(dict(result))
    resources[package_name] = package


def get_file_path(package_name, resource_name):
    package = resources.get(package_name)
    if not package:
        raise ValueError("Package %r does not exist" % package_name)
    path = package.get(resource_name)
    if not path:
        raise ValueError(
            "Resource %r does not exist in %r" % (resources, package_name))
    return path
