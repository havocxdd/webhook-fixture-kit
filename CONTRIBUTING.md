# Contributing to webhook-fixture-kit

Open an issue describing a reproducible need before a large change. Fork the
repository, make a focused change, and add a regression test. Run:

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

Use synthetic or carefully sanitized test data. Do not submit private documents,
API keys, credentials, customer records, or identifying data. Do not add telemetry
or external network dependencies without discussion. Explain compatibility and
tradeoffs in your pull request. Contributions are accepted under the MIT license.
