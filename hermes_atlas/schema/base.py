"""Shared primitives for the declarative canvas schema."""
import math
from typing import Annotated
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field


def no_bool(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not a valid number")
    return value


def coerce_scalar(value):
    if not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value):
        return str(value)
    return value


def coerce_cell(value):
    if value is None:
        return ""
    return coerce_scalar(value)


Text = Annotated[str, Field(max_length=12000)]
Label = Annotated[str, Field(min_length=1, max_length=160)]
Identifier = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")]
Number = Annotated[float, BeforeValidator(no_bool), Field(allow_inf_nan=False, ge=-1e12, le=1e12)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Block(Strict):
    id: Identifier
    title: Label
