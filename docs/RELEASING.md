# Publishing a GitHub alpha release

The repository includes a manually triggered workflow, [Publish alpha release](https://github.com/havocxdd/webhook-fixture-kit/actions/workflows/release.yml). Run on the default branch with a tag matching the version in pyproject.toml. It runs unit tests, builds the wheel and source distribution, validates their metadata, and publishes a GitHub prerelease with the distribution files. The release job uses GitHub's own scoped token; no personal access token or registry credentials are required.

The workflow does **not** publish to PyPI. Confirm the new tag and the release after the workflow finishes. Update CHANGELOG.md and the package version before publishing a future tag. Avoid reusing an existing version.

Before release, run local tests and inspect the relevant examples.
