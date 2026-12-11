"""pgvector column type that works without the `pgvector` Python package.

asyncpg has no native codec for the PostgreSQL ``vector`` type in a plain install.
When the type is unknown, asyncpg falls back to its *text* encoder, so it expects a
string. This type converts ``list[float]`` to the pgvector text representation
(``[1.0,2.0,...]``) on write and back to ``list[float]`` on read, which removes the
need for ``register_vector`` and for the ``pgvector`` package to be installed.
"""

from sqlalchemy.types import UserDefinedType


def vector_to_text(value) -> str:
    return "[{}]".format(",".join(str(float(item)) for item in value))


def text_to_vector(value):
    if value is None:
        return None
    if isinstance(value, (list, tuple)):
        return list(value)
    inner = str(value).strip().strip("[]")
    if not inner:
        return []
    return [float(item) for item in inner.split(",")]


class Vector(UserDefinedType):
    cache_ok = True

    def __init__(self, dim: int | None = None):
        super().__init__()
        self.dim = dim

    def get_col_spec(self, **kw) -> str:
        return f"VECTOR({self.dim})" if self.dim is not None else "VECTOR"

    def bind_processor(self, dialect):
        def process(value):
            if value is None:
                return None
            return vector_to_text(value)

        return process

    def result_processor(self, dialect, coltype):
        def process(value):
            return text_to_vector(value)

        return process
