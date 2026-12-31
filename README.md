# kipferl 🥐

*Roll flat data dough into a typical shape.*

![tests](https://github.com/lu-pl/kipferl/actions/workflows/tests.yaml/badge.svg)
[![coverage](https://coveralls.io/repos/github/lu-pl/kipferl/badge.svg?branch=main&kill_cache=1)](https://coveralls.io/github/lu-pl/kipferl?branch=main)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![docs](https://img.shields.io/badge/docs-lu--pl.github.io%2Fkipferl-643cdb)](https://lu-pl.github.io/kipferl/)


`kipferl` is a Python library for materializing [Pydantic](https://github.com/pydantic/pydantic) models from flat relational data.

> WARNING: This project is in an early stage of development and should be used with caution.


The core idea of `kipferl` is to utilize Pydantic models as a declarative DSL for building Polars query plans.

Instead of writing imperative data transformation code - group this, aggregate that, nest this inside that - users should be able to define the shape of what they want as a Pydantic model hierarchy; and `kipferl` figures out the respective materialization from flat tabular data.

> `kipferl` interprets Pydantic models as DataFrame transformation specifications.


## Introduction 

The `kipferl` library addresses the *structural* [impedance mismatch](https://en.wikipedia.org/wiki/Object%E2%80%93relational_impedance_mismatch) between flat relational data representations and hierarchical object models. It extends Pydantic with a small declarative DSL for expressing grouping, aggregation, and deduplication operations. These transformations are compiled into [Polars](https://github.com/pola-rs/polars) expressions, yielding records that are subsequently validated and materialized as Pydantic model objects.

Although originally developed for implementing typed REST APIs over SPARQL endpoints, the model materializer can be applied to any tabular data representation, including SQL query results, CSV files, dataframes, etc.


## Installation
`kipferl` is a [PEP 621](https://peps.python.org/pep-0621/)-compliant package and available on [PyPI](https://pypi.org/project/kipferl/).

```shell
pip install kipferl
```


## Usage

As mentioned, `kipferl` uses Pydantic model definitions as declarative data transformation instructions, extending Pydantic with a small DSL for grouping and aggregation. 

Nested models are resolved recursively, `list` types are interpreted as aggregation targets and require a `group_by` definition in `ConfigDict`.


### Basic Example

Given simple relational Author/Work data

```python
data = [
    {"name": "Tolkien", "title": "The Hobbit", "year": 1937},
    {"name": "Tolkien", "title": "The Lord of the Rings", "year": 1954},
    {"name": "Tolkien", "title": "The Silmarillion", "year": 1977},
    {"name": "Orwell", "title": "Animal Farm", "year": 1945},
    {"name": "Orwell", "title": "1984", "year": 1949},
]
```

one can define and materialize a Pydantic model like so: 

```python
from collections.abc import Iterator
from pydantic import BaseModel
from kipferl import ConfigDict, ModelMaterializer

class Work(BaseModel):
    title: str
    year: int

class Author(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    works: list[Work]
 
models: Iterator[Author] = ModelMaterializer(model=Author, data=data).generate_models()
```

Here, the `Author` model defines a model aggregation target for the `Author.works` field; the `kipferl` planner will therefore partition the underlying data according to the "name" key and aggregate `Work` objects into a list.

> Note that `kipferl` is recursive on all code paths and ergo enables materialization of arbitrarily nested and aggregated model hierarchies.

The above validates against the `Author` model and serializes to the following JSON representation:

```json
[
    {
        "name": "Tolkien",
        "works": [
            {
                "title": "The Hobbit",
                "year": 1937
            },
            {
                "title": "The Lord of the Rings",
                "year": 1954
            },
            {
                "title": "The Silmarillion",
                "year": 1977
            }
        ]
    },
    {
        "name": "Orwell",
        "works": [
            {
                "title": "Animal Farm",
                "year": 1945
            },
            {
                "title": "1984",
                "year": 1949
            }
        ]
    }
]
```

## Documentation

See the [`kipferl` documentation](https://lu-pl.github.io/kipferl/) for a [getting started guide](https://lu-pl.github.io/kipferl/getting-started/), the [tutorial](https://lu-pl.github.io/kipferl/tutorial/) and the [API reference](https://lu-pl.github.io/kipferl/reference/api/).

