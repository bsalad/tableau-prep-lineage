from setuptools import setup, find_packages

setup(
    name="tableau-lineage-extractor",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
)
