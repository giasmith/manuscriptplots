# Release process

## One-time setup

1. Create/sign in to a PyPI account, verify the email address, and enable two-factor authentication.
2. In the PyPI account's Publishing settings, add a pending GitHub Trusted Publisher:
   - PyPI project name: manuscriptplots
   - Owner: giasmith
   - Repository: manuscriptplots
   - Workflow filename: release.yml
   - Environment name: pypi
3. In GitHub Settings > Environments, create an environment named pypi. Restrict deployments to trusted release tags and configure reviewer approval if appropriate for the repository.
4. Verify the package name is available; a pending publisher does not reserve a name.

Official instructions: https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/

## Each release

- Make changes on a branch, run tests, and open a pull request.
- Update the version in pyproject.toml and src/manuscriptplots/__init__.py together and update CHANGELOG.md. Use semantic version increments for fixes and features.
- Merge after CI succeeds. Choose the matching main commit when creating a GitHub release with tag vX.Y.Z.
- Publish the GitHub release. The release workflow tests the code, verifies version/tag agreement, builds an sdist and wheel, checks both distributions, and (with Trusted Publishing configured) uploads them to PyPI.
- Verify the PyPI release page and installation into a clean environment.

Never paste API tokens or credentials into source code or GitHub Actions YAML. An already published PyPI version cannot simply be overwritten; use a new version for corrections.
