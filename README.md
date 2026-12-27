# Webhook Fixture Kit

Sanitize JSON webhook fixtures and validate event contracts using JSON Pointer assertions, entirely offline.

**Status:** alpha · MIT license · self-contained CLI

[Quick demo](docs/demo.md) · [Report an issue](https://github.com/havocxdd/webhook-fixture-kit/issues) · [Contribute](CONTRIBUTING.md) · [Roadmap](ROADMAP.md)

![Terminal demonstration; text version available in docs/demo.md](docs/demo.svg)

## Install directly from GitHub

With Git and Python installed, try the latest source without cloning manually:

```bash
python -m pip install "git+https://github.com/havocxdd/webhook-fixture-kit.git"
webhook-fixture-kit --help
```

Prefer isolated CLI tools? If you already use pipx, run `pipx install "git+https://github.com/havocxdd/webhook-fixture-kit.git"`.

The project is not being advertised as a published PyPI package. For the included example files, clone the repository instead:

```bash
git clone https://github.com/havocxdd/webhook-fixture-kit.git
cd webhook-fixture-kit
python -m pip install .
```

## Who this is for

- Create a deterministic JSON fixture for an invoice or form event before integration testing.
- Verify expected field types after a webhook payload changes, without an external API.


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

## Related tools

- [agent-skill-lint](https://github.com/havocxdd/agent-skill-lint)
- [adb-fieldkit](https://github.com/havocxdd/adb-fieldkit)

[Find a beginner-friendly contribution](https://github.com/havocxdd/webhook-fixture-kit/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) or share a real reproducible use case.
