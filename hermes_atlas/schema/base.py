"""Shared primitives for the declarative canvas schema."""
import base64
import math
import re
from typing import Annotated
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, HttpUrl, TypeAdapter

_DATA_IMAGE_RE = re.compile(r"^data:image/(webp|jpeg|png);base64,([A-Za-z0-9+/]+={0,2})\Z")
_HTTPS_URL_ADAPTER = TypeAdapter(HttpUrl)


def validate_image_source(value):
    """Accept an HTTPS URL (without credentials) or a bounded raster data:image/(webp|jpeg|png) URI."""
    if value is None:
        return None
    if isinstance(value, str) and value.startswith("data:"):
        if len(value) > 96_000:
            raise ValueError("Inline data:image thumbnail exceeds 96 KB limit")
        match = _DATA_IMAGE_RE.match(value)
        if not match:
            raise ValueError("Inline images must be base64-encoded image/webp, image/jpeg or image/png")
        fmt, payload = match.group(1), match.group(2)
        sample = payload[:32]
        pad = "===="[: (4 - len(sample) % 4) % 4]
        try:
            head = base64.b64decode(sample + pad, validate=False)
        except Exception as exc:
            raise ValueError("Invalid base64 image payload") from exc
        valid_magic = (
            (fmt == "jpeg" and head.startswith(b"\xff\xd8\xff"))
            or (fmt == "png" and head.startswith(b"\x89PNG\r\n\x1a\n"))
            or (fmt == "webp" and len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP")
        )
        if not valid_magic:
            raise ValueError("Inline image header does not match declared media type")
        return value
    url = value if isinstance(value, HttpUrl) else _HTTPS_URL_ADAPTER.validate_python(value)
    if url.scheme != "https" or url.username or url.password:
        raise ValueError("Images require an HTTPS URL without credentials")
    return str(url)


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
ImageSource = Annotated[str, BeforeValidator(validate_image_source)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Block(Strict):
    id: Identifier
    title: Label
