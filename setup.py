from setuptools import setup, find_packages

setup(
    name="reconpilot",
    version="0.1.0",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "typer",
        "structlog",
        "networkx",
        "requests",
        "dnspython",
        "playwright",
        "rich"
    ],
    author="Ashmith Maddala",
    description="Automated attack surface mapping and visualization engine",
    entry_points={
        "console_scripts": [
            "reconpilot=reconpilot.cli:app",
        ],
    },
)
