import json
import re
import zipfile
import stat
from pathlib import Path, PurePosixPath

from .engine import validate_article

LOCALES = ("en", "bm", "zh")
REQUIRED_FILES = {"articles.json", "manifest.json"}
MAX_FILE_BYTES = 20_000_000
FORBIDDEN = re.compile(r"(^|[/\\])(checkpoint(?:\.jsonl)?|failed|secrets?)([/\\.]|$)|\.key$|\.env(?:$|\.)", re.I)


def _load_json(path, label):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        raise ValueError(f"{label}: cannot read valid UTF-8 JSON") from None


def _safe_name(value):
    if not isinstance(value, str):
        raise ValueError(f"unsafe package path: {value!r}")
    path = PurePosixPath(value)
    if not value or "\\" in value or path.is_absolute() or any(part in {"", ".", ".."} for part in value.split("/")):
        raise ValueError(f"unsafe package path: {value!r}")
    return value


def _files(root):
    result = set()
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"symlink not allowed: {path.relative_to(root)}")
        if path.is_file():
            result.add(path.relative_to(root).as_posix())
    return result


def _validate_image(root, article, name):
    image = article.get("image")
    if not isinstance(image, dict):
        raise ValueError(f"{name}: missing image object")
    paths = image.get("paths")
    alt = image.get("alt")
    if not isinstance(paths, dict) or set(paths) != set(LOCALES) or not isinstance(alt, dict) or set(alt) != set(LOCALES) or not all(isinstance(v, str) and v.strip() for v in alt.values()):
        raise ValueError(f"{name}: image paths and nonempty alt text required for en, bm, zh")
    path = _safe_name(image.get("path", ""))
    if set(paths.values()) != {path}:
        raise ValueError(f"{name}: localized image paths must match image.path")
    file = root / path
    if not file.is_file() or file.is_symlink():
        raise ValueError(f"{name}: image file missing or unsafe: {path}")
    try:
        from PIL import Image
    except ImportError:
        raise RuntimeError("Pillow is required to verify WebP images; install Pillow and rerun") from None
    try:
        with Image.open(file) as im:
            if im.format != "WEBP" or im.size != (1520, 640):
                raise ValueError(f"{name}: image must decode as 1520x640 WebP")
            im.verify()
        with Image.open(file) as im:
            if im.format != "WEBP" or im.size != (1520, 640):
                raise ValueError(f"{name}: image must decode as 1520x640 WebP")
            im.load()
    except (OSError, ValueError):
        raise ValueError(f"{name}: corrupt or invalid 1520x640 WebP image") from None


def validate_delivery(package_dir, zip_path, allowlist_path, expected_count, expected_files_path):
    root = Path(package_dir).resolve()
    allowlist = _load_json(Path(allowlist_path), "allowlist")
    expected_files = _load_json(Path(expected_files_path), "expected_files")
    if not isinstance(allowlist, list) or not isinstance(expected_files, list) or not all(isinstance(p, str) for p in expected_files):
        raise ValueError("allowlist and expected_files must be JSON arrays")
    expected_files = [_safe_name(p) for p in expected_files]
    if len(expected_files) != len(set(expected_files)) or not REQUIRED_FILES.issubset(expected_files):
        raise ValueError("expected_files must be unique and include articles.json and manifest.json")
    actual = _files(root)
    if actual != set(expected_files):
        raise ValueError(f"package file allowlist mismatch; unexpected={sorted(actual - set(expected_files))}, missing={sorted(set(expected_files) - actual)}")
    if any(FORBIDDEN.search(p) for p in actual):
        raise ValueError("package includes a secret, key, environment file or checkpoint")
    combined = _load_json(root / "articles.json", "articles.json")
    manifest = _load_json(root / "manifest.json", "manifest.json")
    if not isinstance(combined, list) or len(combined) != expected_count:
        raise ValueError("article count does not match --expected-count")
    metadata = manifest.get("articles") if isinstance(manifest, dict) else None
    if not isinstance(metadata, list) or len(metadata) != expected_count:
        raise ValueError("manifest articles must contain one record per article")
    if not isinstance(manifest.get("limitations"), list) or not manifest["limitations"]:
        raise ValueError("manifest must state delivery limitations")
    meta_by_id = {m.get("id"): m for m in metadata if isinstance(m, dict) and isinstance(m.get("id"), str)}
    if len(meta_by_id) != expected_count:
        raise ValueError("manifest article IDs must be present and unique")
    ids, slugs = set(), set()
    for article in combined:
        if not isinstance(article, dict) or not isinstance(article.get("id"), str) or not article["id"]:
            raise ValueError("each article must have a nonempty id")
        aid = article["id"]
        if aid in ids or article.get("slug") in slugs:
            raise ValueError("article IDs and slugs must be unique")
        ids.add(aid); slugs.add(article.get("slug"))
        meta = meta_by_id.get(aid)
        if not meta or not isinstance(meta.get("primary_keyword"), str) or not meta["primary_keyword"].strip():
            raise ValueError(f"manifest metadata missing for article {aid}")
        if not isinstance(meta.get("category_status"), str) or not meta["category_status"].strip() or not isinstance(meta.get("provenance"), str) or not meta["provenance"].strip() or not isinstance(meta.get("sources"), list) or not meta["sources"]:
            raise ValueError(f"manifest requires category_status, provenance and sources for {aid}")
        article_file = _safe_name(f"articles/{aid}.json")
        individual = _load_json(root / article_file, article_file)
        if not isinstance(individual, dict) or individual != article:
            raise ValueError(f"combined and individual article mismatch: {aid}")
        validate_article({k: v for k, v in individual.items() if k not in {"image", "id"}}, meta["primary_keyword"], LOCALES, allowlist, "markdown")
        for field in ("title", "body", "excerpt"):
            if not isinstance(article.get(field), dict) or set(article[field]) != set(LOCALES):
                raise ValueError(f"{aid}: {field} must contain en, bm, zh")
        _validate_image(root, article, aid)
    if ids != set(meta_by_id):
        raise ValueError("manifest article IDs do not match article IDs")
    if Path(zip_path).is_symlink():
        raise ValueError("ZIP file must not be a symlink")
    with zipfile.ZipFile(zip_path) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        safe = [_safe_name(n) for n in names]
        if len(safe) != len(set(safe)) or set(safe) != set(expected_files):
            raise ValueError("ZIP entries must be unique and exactly match expected_files")
        if any(info.is_dir() or stat.S_ISLNK(info.external_attr >> 16) for info in archive.infolist()):
            raise ValueError("ZIP directories and symlinks are not allowed")
        if any(info.file_size > MAX_FILE_BYTES for info in infos):
            raise ValueError("ZIP entry exceeds 20 MB limit")
        bad = archive.testzip()
        if bad:
            raise ValueError(f"corrupt ZIP entry: {bad}")
        for name in safe:
            with archive.open(name) as member:
                archived = member.read(MAX_FILE_BYTES + 1)
            if len(archived) > MAX_FILE_BYTES or archived != (root / name).read_bytes():
                raise ValueError(f"ZIP/package content mismatch: {name}")
    return {"articles": expected_count, "files": len(expected_files), "zip": str(zip_path)}
