---
last_verified: 2026-12-07
---

# TRS-Filer

[TRS-Filer](https://github.com/elixir-cloud-aai/trs-filer) is a lightweight
implementation of the [GA4GH TRS][ga4gh-trs] API. It serves tools and
workflows.

## Role in the deployment

TRS-Filer is the TRS implementation of the ELIXIR On-Cloud project. Use it
to offer tools and workflows through the TRS API. After you deploy it,
register it in the [Cloud Registry][elixir-cloud-registry], and end every
upgrade or change of it by checking that sync updated its entry (see [After
a deployment or an
upgrade](../using-cloud-registry.md#after-a-deployment-or-an-upgrade)).

## Docs

- [TRS-Filer docs](https://trs-filer.readthedocs.io/)
- [Deployment (Helm chart)](https://trs-filer.readthedocs.io/en/latest/deployment/)
- [Tutorial: Onboard a Data Centre](../data-centre-onboarding-tutorial.md):
  deploy, register and verify TRS-Filer as a data centre of the federation

## In the ELIXIR On-Cloud

The ELIXIR On-Cloud runs one TRS-Filer, the "ELIXIR On-Cloud Tool
Registry". Its address, version and environment are in [its entry in the
Cloud Registry][registry-trs-filer]; the registry's API returns the same
entry (`GET /services/EJW598`):

```bash
curl -fsS "https://elixir-on.cloud/ga4gh/registry/v1/services/EJW598"
```

As of December 2026:

| What | Value |
|---|---|
| Reads | public, without a token |
| Writes | with LS Login access tokens, under the same access rules as the [Cloud Registry](../using-cloud-registry.md) |

List its tools and workflows, and read its service info, at the address of
its registry entry:

```bash
TRS_URL="$(curl -fsS https://elixir-on.cloud/ga4gh/registry/v1/services/EJW598 | python3 -c 'import json, sys; print(json.load(sys.stdin)["url"])')"
curl -fsS "$TRS_URL/tools"
curl -fsS "$TRS_URL/service-info"
```

[registry-trs-filer]: <https://registry.elixir-on.cloud/dashboard/services/view/EJW598>
