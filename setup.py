from setuptools import setup, find_packages

setup(
    name="csvstat",
    version="1.0.0",
    description="Fast CLI tool for instant CSV file statistics",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="technicalanalysis00005-cell",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "csvstat=csvstat.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Topic :: Utilities",
        "Environment :: Console",
    ],
)
