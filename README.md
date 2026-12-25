# jsonschema

Checks JSON documents with [JSON Schema](https://json-schema.org), draft 2020-12, for Foundation programs.

- `Compile` reads a schema once, and refuses one that is wrong. The error tells where.
- `IsValid` answers whether a document fits. `Check` lists every `Problem`, with the `Place` of the value
  as a JSON pointer, the `Rule` that it breaks and a `Reason` for people.
- `NewSet` holds schemas that refer to each other. `Add` puts one in under its address, and `Compile`
  reads the one to check with. Nothing is ever fetched from the network.
- `CheckFormats` makes `format` count, which only describes values otherwise.

All keywords of the draft work, `$dynamicRef` and `unevaluatedProperties` among them. Numbers are compared
whole, so `0.3` is a multiple of `0.1`. Schemas of older drafts are refused.

Expressions are those of [regex](https://github.com/mirkobrombin/foundation-regex), which take linear time
but cannot look ahead. The formats `idn-email`, `idn-hostname` and `uri-template` are not checked, and
`hostname` does not look into names that start with `xn--`.

## Use

```
dependency jsonschema ^0.1.0 registry foundation
dependency jsontree ^0.1.0 registry foundation
```

```foundation
import jsonschema
import jsontree

fn problemsOf(source String) Result<String, String> {
    const schema = jsonschema.Compile(
        "{\"required\":[\"name\"],\"properties\":{\"name\":{\"type\":\"string\"}}}"
    ) else reason {
        return .Err(reason)
    }
    const document = jsontree.Parse(source) else reason {
        return .Err(reason)
    }
    var out = ""
    schema.Check(document).Each(
        fn(at usize, problem jsonschema.Problem) void capture(&out) {
            out += problem.Place + " " + problem.Reason + "\n"
        }
    )
    .Ok(out)
}
```

The tests run the official
[test suite](https://github.com/json-schema-org/JSON-Schema-Test-Suite) of the draft, with the tests of
formats. `gen/main.py` packs it.

## License

MIT OR Apache-2.0.
