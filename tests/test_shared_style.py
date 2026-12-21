"""One stylesheet for every coach page: a template adds layout of its own and nothing else, and every render script
puts the shared sheet into the page it prints.

Templates and render scripts are found by pattern, so a new coach's template is held to the same rule without an edit
here. The look itself is not tested: what is tested is that no page can carry a look of its own."""

import importlib.util
import json
import re

import pytest
from conftest import ROOT, SKILLS

PLUGIN = ROOT / "plugin"
SHEET_PATH = SKILLS / "roadmap" / "assets" / "page-style.html"
SHEET = SHEET_PATH.read_text(encoding="utf-8")
SLOT = "<!-- SHARED STYLE -->"
TEMPLATES = sorted(PLUGIN.rglob("*-template.html"))
RENDER_SCRIPTS = sorted(path for path in PLUGIN.rglob("*.py") if "-template.html" in path.read_text(encoding="utf-8"))
DAY = "2026-12-20"

COMMENT = re.compile(r"/\*.*?\*/|<!--.*?-->", re.DOTALL)
STYLE_BLOCK = re.compile(r"<style[^>]*>(.*?)</style>", re.DOTALL)
STYLE_ATTRIBUTE = re.compile(r"""\sstyle\s*=\s*(?:"([^"]*)"|'([^']*)')""")
PAINT_ATTRIBUTE = re.compile(r"""\s(?:fill|stroke|color|bgcolor|stop-color|flood-color)\s*=""")
CLASS = re.compile(r"\.(-?[A-Za-z_][\w-]*)")
CUSTOM_PROPERTY = re.compile(r"^--")
RAW_COLOUR = re.compile(r"#[0-9A-Fa-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix|light-dark|device-cmyk)\(")
COLOUR_PROPERTY = re.compile(
    r"color|background(-color|-image)?|border(-(top|right|bottom|left|inline|block)(-(start|end))?)?(-color)?|outline(-color)?"
    r"|(box|text)-shadow|fill|stroke|text-decoration(-color)?|caret-color|column-rule(-color)?|accent-color"
)
# What a colour-taking property may say besides a token: line styles, widths and the keywords that name no colour.
NOT_A_COLOUR = {"solid", "dashed", "dotted", "double", "none", "transparent", "currentcolor", "inherit", "initial", "unset", "revert"} | {
    "inset",
    "thin",
    "medium",
    "thick",
    "auto",
    "underline",
}
WORD = re.compile(r"(?<![\w.%#-])([A-Za-z][\w-]*)(\()?")
SIZING_FUNCTIONS = {"calc", "min", "max", "clamp"}


def rules(css, inside=""):
    """Every (selector list, declarations, at-rule it sits in) of a stylesheet, with at-rules such as @media opened."""
    css, found, position = COMMENT.sub("", css), [], 0
    while (start := css.find("{", position)) != -1:
        prelude, depth, end = css[position:start].strip(), 1, start + 1
        while depth:
            depth += {"{": 1, "}": -1}.get(css[end], 0)
            end += 1
        body = css[start + 1 : end - 1]
        if prelude.startswith("@"):
            found += [(prelude, "", inside)] + rules(body, prelude)
        else:
            found.append((prelude, body, inside))
        position = end
    return found + ([(css[position:].strip(), "", inside)] if css[position:].strip() else [])


def selectors(prelude):
    """A selector list split at its top-level commas, so the commas inside :has() and :not() stay with their selector."""
    parts, depth, current = [], 0, ""
    for character in prelude:
        depth += {"(": 1, ")": -1}.get(character, 0)
        if character == "," and not depth:
            parts.append(current.strip())
            current = ""
        else:
            current += character
    return [*parts, current.strip()]


def declarations(body):
    return [(name.strip().lower(), value.strip()) for name, _colon, value in (part.partition(":") for part in body.split(";")) if value.strip()]


def classes(css):
    return {name for prelude, _body, _inside in rules(css) if not prelude.startswith("@") for name in CLASS.findall(prelude)}


SHARED_CLASSES = classes(STYLE_BLOCK.search(SHEET).group(1))


def colour_fault(name, value):
    if RAW_COLOUR.search(value):
        return "a raw colour value"
    if COLOUR_PROPERTY.fullmatch(name):
        for word, call in WORD.findall(re.sub(r"var\(\s*--[\w-]+\s*\)", "", value)):
            if (call and word.lower() not in SIZING_FUNCTIONS) or (not call and word.lower() not in NOT_A_COLOUR):
                return f'a colour that is not a token ("{word}")'
    return None


def problems(template):
    """What a page template does that only the shared sheet may do, one line per fault; none when it holds the rule."""
    found = []
    page = re.sub(r"<!--(?! SHARED STYLE -->).*?-->", "", template, flags=re.DOTALL)
    blocks = STYLE_BLOCK.findall(page)
    if page.count(SLOT) != 1:
        found.append(f'the template needs the comment "{SLOT}" exactly once, in its head; it has {page.count(SLOT)}')
    elif blocks and page.index(SLOT) > page.index("<style"):
        found.append(f"\"{SLOT}\" comes after the template's own style block; put it first, so the page's layout builds on the shared parts")
    if re.search(r"<link\b|<script\b", page, flags=re.IGNORECASE):
        found.append("a page is one self-contained file: no <link> and no <script>")
    if PAINT_ATTRIBUTE.search(STYLE_BLOCK.sub("", page)):
        found.append("an element sets a colour by attribute (fill, stroke, color, bgcolor); colour it in a rule, from a token")
    inline = [first or second for first, second in STYLE_ATTRIBUTE.findall(STYLE_BLOCK.sub("", page))]
    for where, declared in [("style attribute", declarations(body)) for body in inline]:
        found += faults_in(where, declared)
    for prelude, body, _inside in (rule for block in blocks for rule in rules(block)):
        if prelude.startswith("@"):
            if not re.match(r"@(media|supports|container)\b", prelude):
                found.append(f"{prelude}: a template may open only @media, @supports and @container; anything else belongs in the shared sheet")
            continue
        for selector in selectors(prelude):
            if not set(CLASS.findall(selector)) - SHARED_CLASSES:
                found.append(
                    f"{selector}: this is a rule for a shared part, since it names no class of the page's own. Change the part in "
                    f"{SHEET_PATH.name} for every page, or start the selector from a class only this page uses"
                )
        found += faults_in(prelude, declarations(body))
    return found


def faults_in(where, declared):
    found = []
    for name, value in declared:
        if CUSTOM_PROPERTY.match(name):
            found.append(f"{where}: declares the custom property {name}; tokens live only in {SHEET_PATH.name}")
        elif fault := colour_fault(name, value):
            found.append(f"{where}: {name} is {fault}; use a colour token, var(--...), from {SHEET_PATH.name}")
    return found


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def own_layout(extra_css="", body='<p class="mine">x</p>'):
    return f"<html><head>\n{SLOT}\n<style>\n  .mine {{ margin: var(--space-3); }}\n{extra_css}\n</style></head><body>{body}</body></html>"


def test_there_are_templates_and_each_is_filled_by_exactly_one_render_script():
    assert len(TEMPLATES) >= 3 and len(RENDER_SCRIPTS) >= 3
    sources = {path: path.read_text(encoding="utf-8") for path in RENDER_SCRIPTS}
    for template in TEMPLATES:
        assert sum(f'"{template.name}"' in source for source in sources.values()) == 1, f"{template.name} needs one render script that names it"


@pytest.mark.parametrize("template", TEMPLATES, ids=lambda path: path.name)
def test_a_template_adds_only_layout_of_its_own(template):
    found = problems(template.read_text(encoding="utf-8"))
    assert not found, f"{template.relative_to(ROOT)}:\n" + "\n".join(found)


@pytest.mark.parametrize(
    ("template", "refusal"),
    [
        (own_layout("  .mine { --gap: 4px; }"), "declares the custom property --gap"),
        (own_layout("  :root { --accent: var(--now); }"), "declares the custom property --accent"),
        (own_layout("  .mine { color: #2F7A6E; }"), "color is a raw colour value"),
        (own_layout("  .mine { border-left: 2px solid rgb(0 0 0 / 50%); }"), "border-left is a raw colour value"),
        (own_layout("  .mine { box-shadow: 0 1px 2px color-mix(in oklab, var(--line) 50%, var(--bg)); }"), "box-shadow is a raw colour value"),
        (own_layout("  .mine { background: teal; }"), 'background is a colour that is not a token ("teal")'),
        (own_layout("  .mine { background: linear-gradient(var(--bg), var(--sunk)); }"), 'not a token ("linear-gradient")'),
        (own_layout("  @media (max-width: 600px) { .mine { color: #000; } }"), "color is a raw colour value"),
        (own_layout(body='<p class="mine" style="color:#B3261E">x</p>'), "style attribute: color is a raw colour value"),
        (own_layout(body='<svg><circle fill="#2F7A6E"/></svg>'), "sets a colour by attribute"),
        (own_layout("  .card { padding: var(--space-5); }"), ".card: this is a rule for a shared part"),
        (own_layout("  .card .title { font-size: var(--fs-md); }"), ".card .title: this is a rule for a shared part"),
        (own_layout("  .mine, .chip.gap { border-style: solid; }"), ".chip.gap: this is a rule for a shared part"),
        (own_layout("  h2 { font-size: var(--fs-xl); }"), "h2: this is a rule for a shared part"),
        (own_layout("  @media print { table { font-size: var(--fs-xs); } }"), "table: this is a rule for a shared part"),
        (own_layout('  @import url("https://example.com/look.css");'), "a template may open only @media"),
        (own_layout("  @font-face { font-family: Mine; }"), "a template may open only @media"),
        (own_layout().replace(SLOT, ""), f'needs the comment "{SLOT}" exactly once'),
        (own_layout().replace(SLOT, SLOT + SLOT), f'needs the comment "{SLOT}" exactly once'),
        (own_layout().replace(SLOT + "\n", "").replace("</style>", "</style>" + SLOT), "comes after the template's own style block"),
        (own_layout(body='<link rel="stylesheet" href="look.css">'), "one self-contained file"),
    ],
)
def test_a_template_that_brings_a_look_of_its_own_is_refused(template, refusal):
    assert any(refusal in line for line in problems(template)), problems(template)


def test_layout_of_a_pages_own_is_allowed():
    own = "  .mine > .card { margin-bottom: 0; }\n  .mine h2 { border-bottom: 1px dashed var(--line); background: none; }\n"
    own += "  @media (max-width: 600px) { .mine { display: grid; } }"
    assert problems(own_layout(own, '<p class="mine" style="width:35%">x</p>')) == []


def test_the_sheet_is_one_style_block_that_asks_for_nothing_outside_the_page():
    assert SHEET.startswith("<style>") and SHEET.rstrip().endswith("</style>") and SHEET.count("<style") == SHEET.count("</style>") == 1
    css = COMMENT.sub("", SHEET)
    assert not re.search(r"url\(|@import|@font-face|https?:|//|<link|<script|\bsrc\b", css, flags=re.IGNORECASE)
    assert not re.search(r"\{\{|\}\}|REPEAT|<!--", SHEET), "the sheet passes through the script's fill, so it holds nothing fill would read"
    assert SLOT not in SHEET


@pytest.mark.parametrize("script", RENDER_SCRIPTS, ids=lambda path: path.name)
def test_every_render_script_puts_the_sheet_into_its_template_once(script):
    """page_template() is the one place a script reads its template, so nothing it prints can miss the sheet."""
    source, module = script.read_text(encoding="utf-8"), load(script)
    page = module.page_template()
    assert page.count(SHEET.strip()) == 1 and SLOT not in page and page.count("--bg:") == SHEET.count("--bg:")
    assert module.PAGE_STYLE.resolve() == SHEET_PATH and module.STYLE_SLOT == SLOT
    assert source.count("PAGE_TEMPLATE.read_text") == 1 and "PAGE_TEMPLATE.read_text" in source.split("def page_template", 1)[1].split("\ndef ", 1)[0]
    assert source.count("PAGE_TEMPLATE.open") == source.count("open(PAGE_TEMPLATE") == 0


def assert_one_self_contained_page(page):
    # The sheet, plus at most the one block of layout a template may add after it.
    assert page.count(SHEET.strip()) == 1 and SLOT not in page and page.count("<style") in (1, 2)
    assert not re.search(r"<link\b|<script\b|@import|url\(", page, flags=re.IGNORECASE)
    assert not re.search(r"""\ssrc\s*=""", page)


@pytest.mark.parametrize("skill", sorted(path.name for path in SKILLS.iterdir() if path.is_dir()))
def test_every_coachs_printed_page_holds_the_sheet_once(skill):
    (script,), (example,) = (SKILLS / skill / "scripts").glob("*_check.py"), (SKILLS / skill / "assets").glob("example-*.json")
    assert_one_self_contained_page(load(script).render_html(json.loads(example.read_text(encoding="utf-8")), DAY))


def test_the_printed_home_page_holds_the_sheet_once(tmp_path):
    home = load(PLUGIN / "scripts" / "home_index.py")
    assert_one_self_contained_page(home.render(home.template(), tmp_path, DAY))


@pytest.mark.parametrize("skill", sorted(path.name for path in SKILLS.iterdir() if path.is_dir()))
def test_the_slot_written_in_a_save_file_is_text_and_never_a_second_sheet(skill):
    (script,), (example,) = (SKILLS / skill / "scripts").glob("*_check.py"), (SKILLS / skill / "assets").glob("example-*.json")
    document = {**json.loads(example.read_text(encoding="utf-8")), "title": f"Plan {SLOT}"}
    page = load(script).render_html(document, DAY)
    assert_one_self_contained_page(page)
    assert "Plan &lt;!-- SHARED STYLE --&gt;" in page
