from setuptools import setup, find_packages

setup(
    name='maya_tools',
    version='1.0.0',
    packages=find_packages(exclude=['tests*']),
    install_requires=[
        'qtpy',
        'smks_core',
    ],
    entry_points={
        'console_scripts': [
            # Add any command-line scripts here
        ],
    },
    author='Simon Reynaud',
    author_email='reynaud.sim@gmail.com',
    description='Collection of Python concrete for Autodesk Maya',
    long_description='Collection of Python concrete for Autodesk Maya',
    url='http://supa-git.supamonks.lan/smks/maya_tools.git',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: GNU GENERAL PUBLIC LICENSE',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
    ],
)
