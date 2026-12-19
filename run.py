"""Generate a local-only, round-linked review and aggregate diagnostics."""
import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path

from faultline import (baseline, classify, delay, hit, observations, opening, permutation,
                       screen, split, summary)
from grid import extract


def evaluate(data):
    if data.get("scope") != "GC-NA-v2" or any(r["competition"] != "Game Changers NA"
            or r["team_name"] != "Cloud9 GC" for r in data["rounds"]):
        raise ValueError("Invalid audit scope. Rebuild the cache.")
    train, test = split(data["rounds"], allow_patch_transfer=True)
    ranking = screen(train)
    keys = [ranking[0][2], max(ranking, key=lambda row: row[1])[2]]
    results: dict = dict(audit=data["audit"], candidates=len(ranking),
                   split=[len(train), len(test)], cases=[])
    evidence = []
    for key in keys:
        fit, held = [observations(rows, key) for rows in (train, test)]
        ref = baseline(fit)
        intact = [z for z in held if z[0]["first_loss"] is None or z[0]["first_loss"] >= 20000]
        case = dict(key=key, ref=ref, train=summary(fit, ref), test=summary(held, ref),
                    shuffle=permutation(held), paired=permutation(held, matched=True),
                    loadout=permutation(held, economy=True), intact=summary(intact, ref),
                    by_series=sorted([sum(hit(delay(x, y)) for r, x, y in held if r["series"] == s)
                                      for s in {r["series"] for r, _, _ in held}]))
        case["extension"] = [sum(hit(delay(x, y)) and hit(delay(y, opening(r).get("high-gear")))
                                 for r, x, y in rows) for rows in (fit, held)]
        results["cases"].append(case)
        evidence.append(held)
    return results, evidence


def lane(c, style):
    name = escape(c["agent"].title() + " / " + c["ability"].replace("-", " ").title())
    return f'<div class="track"><i class="{style}" style="left:{c["ms"]/200}%"></i></div>' \
           f'<span>{name} · {c["ms"]/1000:.3f}s</span>'


def card(row, ref, extension=True):
    r, x, y = row
    delta = delay(x, y)
    label = classify(delta, ref)
    info = {k: r[k] for k in ("series", "session", "game", "number", "date", "patch",
                               "gear", "start", "anchor", "first_loss", "result")}
    third = opening(r).get("high-gear") if extension else None
    info["observed"] = [x, y, third] if extension else [x, y]
    extra = lane(third, 'c') if third else '<p>High Gear · unobserved in window</p>'
    loss = "No elimination" if r["first_loss"] is None else f"First elimination {r['first_loss']/1000:.1f}s"
    return f"""<article data-flag="{label}">
    <header><b>{label.upper()}</b><strong>{delta/1000:+.3f}s</strong></header>
    <p>{escape(r['date'][:10])} &nbsp; R{r['number']:02} · {escape(r['patch'])} · {'Win' if r['win'] else 'Loss'}</p>
    <small>0s <em>20s</em></small>
    {lane(x, 'a')}{lane(y, 'b')}{extra if extension else ''}
    <p>Loadout {r['gear'][0]:,} vs {r['gear'][1]:,} · {loss}</p>
    <details><summary>Trace to GRID events</summary><pre>{escape(json.dumps(info,indent=2))}</pre></details>
    </article>"""


def report(result, evidence):
    case, control = result["cases"]
    ref = case["ref"]
    held = case["test"]
    rows = sorted((z for z in evidence[0] if z[1] and z[2]), key=lambda z: delay(*z[1:]))
    buckets = Counter(classify(delay(x, y), ref) for _, x, y in rows)
    flags = ["all", *buckets]
    options = "".join(f'<option value="{k}">{k.title()} ({buckets.get(k,len(rows))})</option>' for k in flags)
    template = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    values = dict(total=held["n"], anchors=held["anchors"], matched=len(rows),
                  hits=held["timing"][5000][0], expected=f'{case["shuffle"][0]:.2f}',
                  paired=case["paired"][0], sample=ref[2], typical=f'{ref[0]/1000:.3f}' if ref[0] else 'unknown',
                  cutoff=f'{(ref[0]+max(1000,3*1.4826*ref[1]))/1000:.3f}' if ref[0] else 'unknown',
                  reverse=buckets["reversed"], fit=case["train"]["n"],
                  prior=case["extension"][0], later=case["extension"][1],
                  control=control["test"]["timing"][5000][0],
                  control_n=control["test"]["n"], control_null=f'{control["shuffle"][0]:.2f}',
                  options=options, cards="".join(card(row, ref) for row in rows))
    for name, value in values.items():
        template = template.replace("[[" + name + "]]", str(value))
    return template


def main():
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--root", type=Path, help="External licensed data directory")
    source.add_argument("--cached", action="store_true", help="Reuse previous local extract")
    args = parser.parse_args()
    out = Path(__file__).resolve().parent / "local"
    out.mkdir(exist_ok=True)
    cache = out / "cache.json"
    if args.root:
        data = extract(args.root)
        cache.write_text(json.dumps(data), encoding="utf-8")
    else:
        data = json.loads(cache.read_text(encoding="utf-8"))
    result, evidence = evaluate(data)
    aggregate = json.dumps(result, indent=2)
    (out / "summary.json").write_text(aggregate, encoding="utf-8")
    (out / "review.html").write_text(report(result, evidence), encoding="utf-8")
    print(aggregate)


if __name__ == "__main__":
    main()
