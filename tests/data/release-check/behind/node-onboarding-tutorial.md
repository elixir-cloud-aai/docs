# Node onboarding (excerpt, before the move to TESK chart 0.5.2)

Download the chart of the release and verify it:

```sh
gh release download v0.5.0 --repo elixir-cloud-aai/TESK --pattern 'tesk-*'
```

The chart runs the image `elixircloud/tesk-api:2.1.0`.

!!! note "Upgrading from chart 0.4.0"
    Read the [upgrade notes of chart 0.4.0][tesk-upgrading-040] first.

The BIH Node runs [chart 0.4.0][tesk-bih] for now.

Install the sidecar:

```sh
git clone --depth 1 --branch v0.3.1 https://github.com/elixir-cloud-aai/Pubgrade-Sidecar.git
```

TESK implements [TES 1.1][tes-spec].

[tes-spec]: <https://github.com/ga4gh/task-execution-schemas/releases/tag/v1.1>
[tesk-api]: <https://github.com/elixir-cloud-aai/TESK/blob/v0.5.0/docs/api.md>
[tesk-api-token-validation]: <https://github.com/elixir-cloud-aai/tesk-api/blob/v2.1.0/docs/access-control.md#token-validation>
[tesk-bih]: <https://github.com/elixir-cloud-aai/TESK/releases/tag/v0.4.0>
[tesk-deployment]: <https://github.com/elixir-cloud-aai/TESK/blob/v0.5.0/docs/deployment.md>
<!-- historical -->
[tesk-upgrading-040]: <https://github.com/elixir-cloud-aai/TESK/blob/v0.3.0/docs/upgrading.md>
[trsfiler-docs]: <https://trs-filer.readthedocs.io/en/v0.5.0/>
