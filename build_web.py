"""Pack an offline native ES module. No local snapshot is read by this build."""
from hashlib import sha256
from pathlib import Path
import json

from contract import canonical, synthetic, validate, SCHEMA

ROOT = Path(__file__).resolve().parent
UI = ROOT / "ui"
WEB = ROOT / "web"


def main():
    schema = SCHEMA.read_text(encoding="utf8")
    if sha256(schema.encode()).hexdigest() != "11c25c56ff7348533f15a1c67ab4d94d76fb927c62bda17a72bd264fd284ddcc":
        raise ValueError("Consumer requires the frozen 2.0.0 schema")
    demo = synthetic()
    validate(demo, schema=True)
    if demo["source"] != "synthetic":
        raise ValueError("The only distributable source is the generated demo")
    data = canonical(demo)
    scripts = ["const schema = " + canonical(json.loads(schema)), "const demo = " + data]
    for file in (ROOT / "timing_engine.mjs", UI / "snapshot.js", UI / "scouting.js", UI / "app.js"):
        scripts.append("// " + file.name + "\n" + file.read_text(encoding="utf8"))
    code = "\n;\n".join(scripts)
    if "</script" in code.lower():
        raise ValueError("Inline script terminator")
    html = (UI/"shell.html").read_text(encoding="utf8")
    notice = (ROOT/"LICENSE").read_text(encoding="utf8")
    html = html.replace("<!doctype html>", "<!doctype html>\n<!--\n" + notice + "-->")
    html = html.replace("/* STYLE */","\n".join((UI/f).read_text(encoding="utf8") for f in ("app.css","scouting.css")))
    html = html.replace("/* MODULE */",code)
    WEB.mkdir(exist_ok=True)
    for name,content in (("index.html",html),("synthetic.2.0.json",data)):
        (WEB/name).write_text(content,encoding="utf8",newline="\n")
        print(name,sha256(content.encode()).hexdigest())


if __name__ == "__main__":
    main()
