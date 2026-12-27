# Webhook Fixture Kit

Turn a local JSON webhook payload into a reusable test fixture, redact commonly sensitive fields, and verify event contracts before integrating with automation services or backend APIs.

- Recursively redact recognized credential and personal-data field names.
- Normalize HTTP header names and remove recognized sensitive header values.
- Add custom redaction keys for your own payloads.
- Assert field existence, JSON type and equality with standard JSON Pointer paths.
- Compare JSON fixtures deterministically without printing raw values.

All processing is local. No web server, request replay, network calls or credentials are required.

## Quick start

Requires Python 3.10+.

```bash
python -m pip install .
webhook-fixture-kit make --body examples/body.json --headers examples/headers.json --path /hooks/invoice --out fixture.json
webhook-fixture-kit verify fixture.json examples/rules.json
webhook-fixture-kit verify fixture.json examples/rules.json --json
webhook-fixture-kit compare fixture.json fixture.json
```

The supplied examples are fictional. The verification example checks five assertions.

Add --redact-key customer_id (repeatable) when you know other fields should be removed.

## Contract format

Rules are a JSON array. Each rule specifies a pointer into the fixture and one or more of:

- exists (boolean)
- type (object, array, string, number, integer, boolean, null)
- equals (any JSON value)

Assertions in one rule are combined with AND. See examples/rules.json. Verification returns 0 on success, 1 when an assertion fails and 2 for invalid input.

## Safety and limitations

This is a fixture preparation utility, not an anonymizer, signature verifier or comprehensive privacy scanner. Redaction is based on field names; sensitive values in unknown fields, text strings, identifiers and path segments may remain. Never publish fixtures without manually reviewing them. Use synthetic payloads wherever practical. Output files are created only if they don't already exist.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

MIT license; alpha release.
