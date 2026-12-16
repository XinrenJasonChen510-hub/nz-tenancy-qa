from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen


REPO = Path(r"C:\Users\53544\Documents\nz-tenancy-qa")
RAW = REPO / "data" / "raw"
SOURCES = [
    ("01_bond_lodgement.txt", "Lodging a bond", "https://www.tenancy.govt.nz/rent-bond-and-bills/bond/about-lodging-a-bond/"),
    ("11_charging_a_bond.txt", "Charging a bond", "https://www.tenancy.govt.nz/rent-bond-and-bills/bond/charging-a-bond/"),
    ("12_charging_a_general_bond.txt", "Charging a general bond", "https://www.tenancy.govt.nz/rent-bond-and-bills/bond/charging-a-bond/charging-a-general-bond/"),
    ("13_charging_a_pet_bond.txt", "Charging a pet bond", "https://www.tenancy.govt.nz/rent-bond-and-bills/bond/charging-a-bond/charging-a-pet-bond/"),
    ("02_bond_refund.txt", "Refunding a general bond", "https://www.tenancy.govt.nz/rent-bond-and-bills/bond/refunding-a-bond/refunding-a-general-bond/"),
    ("03_rent_increases.txt", "Rent increases and reductions", "https://www.tenancy.govt.nz/rent-bond-and-bills/rent/increasing-rent/"),
    ("04_ending_notice.txt", "Giving notice to end a tenancy", "https://www.tenancy.govt.nz/ending-a-tenancy/giving-notice-to-end-tenancy/"),
    ("05_tenant_ending_process.txt", "Tenants: ending a tenancy process", "https://www.tenancy.govt.nz/ending-a-tenancy/tenants-ending-a-tenancy-process/"),
    ("06_maintenance.txt", "General maintenance responsibilities", "https://www.tenancy.govt.nz/maintenance-and-inspections/regular-maintenance/maintaining-the-property/"),
    ("07_damage_repairs.txt", "Damage and repairs", "https://www.tenancy.govt.nz/maintenance-and-inspections/damage-and-repairs/"),
    ("08_property_access.txt", "Access to the rental property", "https://www.tenancy.govt.nz/maintenance-and-inspections/access/"),
    ("09_inspections.txt", "Inspections", "https://www.tenancy.govt.nz/maintenance-and-inspections/inspections/"),
    ("10_quiet_enjoyment.txt", "Quiet enjoyment", "https://www.tenancy.govt.nz/maintenance-and-inspections/quiet-enjoyment/"),
]


class MainText(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "aside", "svg", "noscript"}
    SKIP_MARKERS = (
        "navigation", "nav-", "menu", "breadcrumb", "sidebar", "search",
        "landing__secondary", "resources-list__relatedcontent", "rating",
    )
    BREAKS = {"p", "br", "h1", "h2", "h3", "h4", "li", "div", "section", "tr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.stack: list[tuple[str, bool, bool, bool, bool]] = []
        self.main_depth = 0
        self.content_depth = 0
        self.found_content = False
        self.lines: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {key.lower(): (value or "").lower() for key, value in attrs}
        class_and_id = f"{attr_map.get('class', '')} {attr_map.get('id', '')}"
        blocked = tag in self.SKIP or any(marker in class_and_id for marker in self.SKIP_MARKERS)
        is_main_container = attr_map.get("id") == "main"
        target_classes = set(attr_map.get("class", "").split())
        is_content_container = "wrapper_content" in target_classes and self.content_depth > 0
        is_main_tag = tag in {"main", "article"} and not blocked
        self.stack.append((tag, blocked, is_main_container, is_content_container, is_main_tag))
        if blocked:
            self.skip_depth += 1
        if is_main_container:
            self.content_depth += 1
            self.found_content = True
        if is_content_container or is_main_tag:
            self.main_depth += 1
        if tag in self.BREAKS:
            self.lines.append("\n")

    def handle_endtag(self, tag: str) -> None:
        match = next((i for i in range(len(self.stack) - 1, -1, -1) if self.stack[i][0] == tag), None)
        if match is not None:
            removed = self.stack[match:]
            self.skip_depth -= sum(blocked for _, blocked, _, _, _ in removed)
            self.content_depth -= sum(is_main for _, _, is_main, _, _ in removed)
            self.main_depth -= sum(is_content or is_main_tag for _, _, _, is_content, is_main_tag in removed)
            del self.stack[match:]
        if tag in self.BREAKS:
            self.lines.append("\n")

    def handle_data(self, data: str) -> None:
        if self.skip_depth == 0 and self.found_content and self.main_depth > 0:
            clean = " ".join(data.split())
            if clean:
                self.lines.append(clean)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for filename, title, url in SOURCES:
        request = Request(url, headers={"User-Agent": "NZTenancyQA-learning-project/1.0"})
        with urlopen(request, timeout=30) as response:
            html = response.read().decode("utf-8", errors="replace")
        parser = MainText()
        parser.feed(html)
        body = "\n".join(part.strip() for part in "".join(parser.lines).splitlines() if part.strip())
        if len(body) < 300:
            raise RuntimeError(f"Extracted too little text from {url}; no file written for this page.")
        output = (
            f"Title: {title}\n"
            f"Source: Tenancy Services, New Zealand Ministry of Business, Innovation and Employment\n"
            f"Source URL: {url}\n"
            f"Retrieved: 2026-12-16\n\n"
            f"{body}\n"
        )
        (RAW / filename).write_text(output, encoding="utf-8")
        print(f"Saved {filename}: {len(body.split())} words")


if __name__ == "__main__":
    main()
