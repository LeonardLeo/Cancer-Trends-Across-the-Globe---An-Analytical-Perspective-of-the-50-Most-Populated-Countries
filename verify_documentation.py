"""Check that the published documentation points to current report captures."""
from pathlib import Path
import re

readme=Path("README.md").read_text(encoding="utf-8")
paths=set(re.findall(r"\]\((docs/screenshots/[^)]+\.jpg)\)",readme))
expected={f"docs/screenshots/{device}-{view}.jpg" for device in ("desktop","mobile") for view in ("coverage","relationships","quality")}
assert paths==expected, (paths,expected)
assert "docs/correlations.svg" not in readme
for path in sorted(paths):
    data=Path(path).read_bytes()
    assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9"),path
    assert len(data)>10000,path
assert Path("docs/verified-associations.json").is_file()
assert Path("results/atlas.html").is_file()
print("Documentation and current screenshot checks passed")
