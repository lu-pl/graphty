<div align="center">

# kipferl 🥐

*Roll flat data into a typical shape.*

[![tests](https://github.com/lu-pl/kipferl/actions/workflows/tests.yaml/badge.svg)](https://github.com/lu-pl/kipferl/actions/workflows/tests.yaml)
[![coverage](https://coveralls.io/repos/github/lu-pl/kipferl/badge.svg?branch=main&kill_cache=1)](https://coveralls.io/github/lu-pl/kipferl?branch=main)
[![PyPI](https://img.shields.io/pypi/v/kipferl)](https://pypi.org/project/kipferl/)
[![docs](https://img.shields.io/badge/docs-lu--pl.github.io%2Fkipferl-643cdb)](https://lu-pl.github.io/kipferl/)

</div>

`kipferl` turns flat rows from SQL, SPARQL, CSV or any dataframe into [Pydantic](https://docs.pydantic.dev) models.  
You describe the target shape as a model hierarchy; and `kipferl` compiles it into a
[Polars](https://pola.rs) query plan that groups, aggregates and nests the data.

> [!WARNING]
> `kipferl` is in an early stage of development.

## Installation

```shell
pip install kipferl
```

## Example

Given flat data and a nested model like

```python
from pydantic import BaseModel
from kipferl import ConfigDict, ModelMaterializer

data = [
    {"name": "Tolkien", "title": "The Hobbit", "year": 1937},
    {"name": "Tolkien", "title": "The Lord of the Rings", "year": 1954},
    {"name": "Tolkien", "title": "The Silmarillion", "year": 1977},
    {"name": "Orwell", "title": "Animal Farm", "year": 1945},
    {"name": "Orwell", "title": "1984", "year": 1949},
]

class Work(BaseModel):
    title: str
    year: int

class Author(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    works: list[Work]

authors = ModelMaterializer(model=Author, data=data).generate_models()
```

the `kipferl` materializer generates the following models:

```python
Author(
    name='Tolkien',
    works=[
        Work(title='The Hobbit', year=1937),
        Work(title='The Lord of the Rings', year=1954),
        Work(title='The Silmarillion', year=1977),
    ],
)
Author(
    name='Orwell',
    works=[
        Work(title='Animal Farm', year=1945),
        Work(title='1984', year=1949),
    ],
)
```

The `group_by="name"` config tells `kipferl` which rows belong to one author; the `list[Work]` field collects them. Models nest to any depth.

## Documentation

The [documentation](https://lu-pl.github.io/kipferl/) has a
[getting started guide](https://lu-pl.github.io/kipferl/getting-started/),
a [tutorial](https://lu-pl.github.io/kipferl/tutorial/) and the
[API reference](https://lu-pl.github.io/kipferl/reference/api/).
