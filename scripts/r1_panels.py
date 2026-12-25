"""Package print-size inputs to Fig 3 and S2 Fig without storing finished plates.

The original 2,400 by 1,800 RGB views remain in results/renders3d. The same
Lanczos projection feeds both the full figure build and the compact replay.
Compression after projection is lossless. The archive stores one RGB panel
per set and unsigned differences from it for other slots of the same scene.
All labels, scores, drawings and page layouts are generated separately.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path, PurePosixPath
import numpy as np
from PIL import Image


def dimensions(name: str) -> tuple[int, int]:
    """Match or exceed the rendered pixel dimensions at the published scale."""
    width = 1260 if "showcase_18_" in name else 912 if "_detail" in name else 720
    return width, width * 3 // 4


def project(path: Path) -> np.ndarray:
    """Use the plotting backend's Lanczos filter on the full uncropped view."""
    from matplotlib import image
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    pixels = image.imread(path)
    if pixels.shape != (1800, 2400, 3):
        raise ValueError(f"Unexpected original panel size or channels in {path}")
    w, h = dimensions(path.name)
    fig = Figure(figsize=(w / 100, h / 100), dpi=100)
    canvas = FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.imshow(pixels, interpolation="lanczos")
    ax.axis("off")
    canvas.draw()
    assert canvas.get_width_height() == (w, h)
    rgb = np.asarray(canvas.buffer_rgba())[:, :, :3].copy()
    fig.clear()
    return rgb


def read(path: Path) -> np.ndarray:
    """Select the full or self-contained route for an illustration panel."""
    with Image.open(path) as img:
        if img.mode == "RGB" and img.size == dimensions(path.name):
            return np.asarray(img, dtype=np.float32) / 255
    return project(path).astype(np.float32) / 255


def anchor(name: str) -> str:
    """Only reference the daytime view of the same area, strategy and camera."""
    return name.replace("_night", "_day").replace("_dinner", "_day")


def encode(array: np.ndarray) -> bytes:
    """Use PNG for both full RGB data and reversible RGB differences."""
    buf = BytesIO()
    Image.fromarray(array).save(buf, format="PNG", compress_level=9)
    return buf.getvalue()


def package(source: Path, names: Iterable[str]) -> Iterator[tuple[str, bytes]]:
    """Yield the reversible display inputs and an explicit reconstruction index."""
    rows, anchors = [], {}
    for number, name in enumerate(sorted(names), 1):
        pixels = project(source / name)
        key = anchor(name)
        base = anchors.get(key)
        if name == key:
            anchors[key] = pixels
            key = ""
            data = pixels
        else:
            if base is None or base.shape != pixels.shape:
                raise ValueError(f"Missing matching display panel for {name}")
            data = np.subtract(pixels, base, dtype=np.uint8)
            assert np.array_equal(np.add(base, data, dtype=np.uint8), pixels)
        member = f"panels/{number:02d}" + (".delta" if key else ".png")
        packed = encode(data)
        with Image.open(BytesIO(packed)) as image:
            assert np.array_equal(np.asarray(image), data)
        rows.append(
            [name, member, key, *dimensions(name), sha256(pixels.tobytes()).hexdigest()]
        )
        yield member, packed
    table = StringIO(newline="")
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(["path", "member", "base", "width", "height", "rgb_sha256"])
    writer.writerows(rows)
    yield "panels/index.csv", table.getvalue().encode("utf8")


def safe_child(root: Path, name: str) -> Path:
    """Only allow manifest paths within the selected folder."""
    path = PurePosixPath(name)
    target = (root / path).resolve()
    if (
        path.is_absolute()
        or "\\" in name
        or ".." in path.parts
        or root.resolve() not in target.parents
    ):
        raise ValueError("Unexpected panel path")
    return target


def restore(root: Path, destination: Path, names: Iterable[str]) -> int:
    """Expand the display inputs in a fresh working directory and check RGB digests."""
    with (root / "panels/index.csv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if sorted(row["path"] for row in rows) != sorted(set(names)):
        raise ValueError("Panel manifest differs from the original view roster")
    for row in rows:
        name, key = row["path"], row["base"]
        if key != ("" if name == anchor(name) else anchor(name)):
            raise ValueError(f"Invalid reference panel for {name}")
        size = int(row["width"]), int(row["height"])
        if size != dimensions(name) or not row["member"].startswith("panels/"):
            raise ValueError(f"Invalid panel index for {name}")
        target = safe_child(destination, name)
        if target.exists():
            raise FileExistsError(target)
        source = safe_child(root, row["member"])
        with Image.open(source) as image:
            if image.mode != "RGB" or image.size != dimensions(name):
                raise ValueError(f"Unexpected RGB panel shape for {name}")
            data = np.asarray(image).copy()
        if key:
            with Image.open(safe_child(destination, key)) as base:
                data = np.add(data, np.asarray(base), dtype=np.uint8)
        if sha256(data.tobytes()).hexdigest() != row["rgb_sha256"]:
            raise ValueError(f"Incorrect decoded RGB data for {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(encode(data))
    return len(rows)


if __name__ == "__main__":
    root = Path.cwd()
    with (root / "VIEW_CHECKSUMS.csv").open(encoding="utf8", newline="") as f:
        names = [row["path"] for row in csv.DictReader(f)]
    if len(names) != 20 or len(set(names)) != 20:
        raise ValueError("Incomplete original view roster")
    count = restore(root, root / "results/renders3d", names)
    print("Verified and restored", count, "illustration inputs")
