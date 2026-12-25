"""Packs the tests of draft 2020-12 and the schema of schemas.

Run it with the directory `validation/tests` of
https://github.com/json-schema-org/JSON-Schema-Test-Suite and a directory with
the files of https://json-schema.org/draft/2020-12/schema, named like
`meta_core.json`. A case has its name, whether formats count, the schema, the
schemas that it refers to, and the values with whether they are right.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKIPPED = {"format-idn-email", "format-idn-hostname", "format-uri-template"}
# The package does not read what the labels of international names stand for.
LABELS = "validation of A-label (punycode) host names"


def applies(rule, version=2020):
    right = True
    for part in rule.split(","):
        sign, number = re.match(r"(<=|=|)(\d+)", part).groups()
        number = int(number)
        right = {"": version >= number, "<=": version <= number, "=": version == number}[sign]
        if version <= number:
            break
    return right


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


cases = []
for name in sorted(os.listdir(sys.argv[1])):
    if not name.endswith(".json") or name[:-5] in SKIPPED:
        continue
    with open(os.path.join(sys.argv[1], name), encoding="utf-8") as file:
        for case in json.load(file)["tests"]:
            if applies(case.get("compatibility", "3")) and case["description"] != LABELS:
                tests = [[test["description"], test["data"], test["valid"]] for test in case["tests"]]
                cases.append([name[:-5] + ": " + case["description"], "format-assertion" in case.get("tags", []),
                              case["schema"], case.get("externalSchemas", {}), tests])
with open(os.path.join(HERE, "..", "testdata", "suite.json"), "w", encoding="utf-8") as out:
    out.write("[\n" + ",\n".join(map(compact, cases)) + "\n]\n")

lines = ["package jsonschema", "", "// The schemas that describe schemas, as json-schema.org publishes them.",
         "// `gen/main.py` writes this file.", "fn metaSchemas() [8]String {", "    ["]
names = sorted(os.listdir(sys.argv[2]))
for at, name in enumerate(names):
    with open(os.path.join(sys.argv[2], name), encoding="utf-8") as file:
        text = compact(json.load(file)).replace("\\", "\\\\").replace('"', '\\"')
    pieces = []
    for sign in re.findall(r"\\.|[^\\]", text):
        if not pieces or len(pieces[-1]) + len(sign) > 62:
            pieces.append("")
        pieces[-1] += sign
    joined = " +\n            ".join(f'"{piece}"' for piece in pieces)
    lines.append("        " + joined + ("," if at < len(names) - 1 else ""))
lines += ["    ]", "}"]
with open(os.path.join(HERE, "..", "src", "meta.fn"), "w", encoding="utf-8") as out:
    out.write("\n".join(lines) + "\n")
