# NCAA 180 Asset Library

## Promotion workflow

Transfer promotion is manual. The workflow validates and tests a batch, then opens review pull requests. It does not merge them or write promoted files directly to either repository's `main`. Original masters are preserved; a replaced master moves to `Archive`.

For paired promotions, merge the App pull request first and the Asset pull request second. If the App change merges but the Asset change does not, the source remains in `Transfer`; a rerun classifies it as `UNCHANGED` and finishes the Asset move. Asset first has no equivalent recovery path.

The promotion workflow opens its Asset pull request using `GITHUB_TOKEN`. GitHub does not trigger the Asset pull request check for that pull request. The promotion workflow runs the tests before publishing the pull request.

## Owner setup

1. In Asset repository Settings → Actions → General, enable the setting that lets GitHub Actions create pull requests.
2. Add the Asset Actions secret `APP_PROMOTION_TOKEN`. Use a fine-grained token restricted to the App repository with Contents and Pull requests read/write permissions only. Keep the value in GitHub Secrets; never put it in files or pull request text.

## Migration review

`migration-manifest.csv` records each file action and original Git blob and mode. The migration audit runs for the initial migration review and when the manifest changes. Every pull request runs the test suite and the protected-file diff guard.
