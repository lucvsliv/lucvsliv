import json
import os
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


SVG_NAMESPACE = "http://www.w3.org/2000/svg"
ROOT = Path(__file__).resolve().parent


def github_api(*args):
    output = subprocess.check_output(["gh", "api", *args], text=True)
    return json.loads(output)


def main():
    username = os.environ.get("GITHUB_REPOSITORY_OWNER", "lucvsliv")
    profile = github_api(f"users/{username}")
    pages = github_api(f"users/{username}/repos?per_page=100", "--paginate", "--slurp")
    stats = {
        "repositories": profile["public_repos"],
        "stars": sum(repo["stargazers_count"] for page in pages for repo in page),
        "followers": profile["followers"],
    }

    ET.register_namespace("", SVG_NAMESPACE)
    cards = {}
    for theme in ("light", "dark"):
        path = ROOT / f"profile-{theme}.svg"
        svg = ET.fromstring(path.read_bytes())
        for name, count in stats.items():
            svg.find(f".//{{{SVG_NAMESPACE}}}text[@id='{name}']").text = f"{count:,}"
        cards[path] = ET.tostring(svg, encoding="unicode") + "\n"

    for path, svg in cards.items():
        path.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
