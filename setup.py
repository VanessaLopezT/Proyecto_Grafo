from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="proyecto_grafo",
    version="0.1.0",
    author="Tu Nombre",
    author_email="tu@email.com",
    description="Procesamiento de texto para extracción de entidades y generación de grafos de conocimiento",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/tuusuario/proyecto_grafo",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.6',
    install_requires=[
        'networkx>=2.5',
        'pyvis>=0.1.9',
        'pymupdf>=1.19.0',
        'spacy>=3.0.0',
        'transformers>=4.0.0',
    ],
    entry_points={
        'console_scripts': [
            'proyecto-grafo=proyecto_grafo.__main__:main',
        ],
    },
)
