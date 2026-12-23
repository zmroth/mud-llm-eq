from setuptools import setup, find_packages

setup(
    name="mud_llm_eq",
    version="0.1",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "websockets>=13.0",
        "aiohttp>=3.8.4",
        "pytest>=7.3.1",
        "python-dotenv>=1.0.0",
        "aioconsole>=0.7.0",
    ],
)