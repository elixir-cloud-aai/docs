---
last_verified: 2026-12-07
---

# Demos: Start Here

This section lists the demos and testbeds of ELIXIR On-Cloud: what each one
shows, whether it still works as described, and how to run the ones that
do. Each demo lives in its own repository, with its own instructions;
the pages here say what to expect and where to start. One page is not a
demo to run: [TES Gateway for ELIXIR-STEERS](steers-tes-gateway.md) is a
page of facts about the live services, with no repository, quick start or
CI of its own.

## Status

Each demo has one of these states:

- **Current:** works as its repository (or, for a page of facts about the
  live services, its page) describes, with the versions of the products that
  it names. These can be older than the current releases.
- **Outdated:** still useful, but no longer works as its repository
  describes. Its page here lists what differs today and how to work around
  it.
- **Retired:** kept for the record only. It is not maintained, and depends on
  services or versions that no longer exist. Don't build on it.

## Overview

| Demo | Status | What it shows | Instructions |
|---|---|---|---|
| [End to end across Nodes](../researchers/tutorial-end-to-end.md) | Current | The whole chain on the live services of the deployment: tasks through proTES to the TESK and Poiesis services of the FI and CZ Nodes, Nextflow and WDL workflows on Conquest, which sends their tasks through proTES, and a federated learning run from Krini, with an LS Login token from Krini. Needs compute access. Ran end to end on 2026-12-02 ([generic-issues#44][gi-44]). | [Tutorial: End to End Across Nodes](../researchers/tutorial-end-to-end.md) |
| [TES gateway for ELIXIR-STEERS](steers-tes-gateway.md) | Current | The TES gateway proTES as delivered for ELIXIR-STEERS Task 3.4: what was committed, what runs on the live services, the evidence, the features that save compute and what is planned. A page of facts with links to runs and releases, not something to run. | [TES Gateway for ELIXIR-STEERS](steers-tes-gateway.md) |
| [Token exchange testbed][repo-txf] | Current | Per-hop OAuth 2.0 token exchange with LS Login along a chain of services, from a front end through a WES and the proTES gateway to TES nodes. Runs on your computer against a local mock of LS Login. | [Token Exchange Testbed](token-exchange-testbed.md) |
| [NVFlare on WES and TES testbed][repo-nvflare] | Current | A federated learning job with NVIDIA FLARE, started through GA4GH WES, with one GA4GH TES task per site, directly or through proTES. Runs on your computer with two local Funnel instances and synthetic data. On 2026-12-02, a run started from the Krini portal trained the model on four sites through proTES, TESK and Poiesis at the FI and CZ Nodes, with an LS Login token, and its federated model reached a holdout accuracy of 1.000 (see its [report][nvflare-report]). [Release 0.2.1][nvflare-release] (2026-12-07), with its [docs][nvflare-docs]. | [NVFlare Testbed](nvflare-wes-testbed.md) |
| [Federated analytics][repo-fa] (`elixir-cloud-demos`) | Current | The same analysis at two Nodes as GA4GH TES tasks, directly or through proTES; only aggregates leave the Nodes. Runs on your computer with `--local`, or against your own TES services. | [Demo README][repo-fa] |
| [GA4GH SDK upgrade][repo-sdk] | Current | Plan and guide of a BioHackathon Europe 2026 project. Its goal: the command line tool of the GA4GH SDK sends tasks to proTES with an LS Login token. The tool sends tokens and runs TES tasks and WES workflows. [Release 0.1.0][sdk-release] of the SDK (2026-11-24) also has a `login` command for the OpenID Connect device flow, which LS Login offers ([ga4gh-sdk#248][sdk-248]); [Use the Command Line](../researchers/cli.md) describes this release, with a token that you get yourself. | [Use the Command Line](../researchers/cli.md) and the [project docs][docs-sdk] |
| [Hybrid cloud via TES][repo-hybrid] (`demo-tes-hybrid-cloud`) | Current | A Snakemake workflow on the TES services of several Nodes, one after the other, and then on all of them through proTES. Runs on your computer with two local Funnel instances, proTES 0.6.0 (not the current release) and an S3 service, or on your own services. Its latest CI run (2026-11-17) passed. | [Run Workflows Across Nodes](../researchers/federated-workflows.md) |
| [Crypt4GH with proTES][repo-crypt4gh] (`protes-middleware-crypt4gh`) | Outdated | A task on Crypt4GH-encrypted files that are decrypted only inside the task's container, through a proTES middleware and Funnel. No release of proTES runs it: proTES 0.4.0 and later run plugins instead of middlewares, and 0.3.0 and earlier refuse the released middleware at startup. The repository is archived. | [Crypt4GH with proTES](../researchers/crypt4gh-with-protes.md) |
| [Demo 2023-ecp-f2f][repo-f2f] (`elixir-cloud-demos`) | Retired | Tasks with `curl` and `py-tes` on TESK and Funnel, distribution through proTES, and a CWL workflow with `cwl-tes`, as shown at the ELIXIR Compute Platform meeting in February 2023. | [Retired demos](#retired-demos) |
| [Demo workflows][repo-workflows] (`demo-workflows`) | Retired | CWL and Snakemake workflows (GWAS, hash splitter, sequence comparison, rare diseases) for tests of the stack from 2019 to 2022. | [Retired demos](#retired-demos) |

The states were checked on 2026-12-07, against the default branch of each
repository, its releases and its latest CI run: `token-exchange-flow-testbed`
at `df1f023`, `nvflare-wes-testbed` at `0740dea` (release 0.2.1),
`biohackeu26-ga4gh-sdk-upgrade` at `601d89b`, `demo-tes-hybrid-cloud` at
`baae08b`, `protes-middleware-crypt4gh` at `2c33121`, `elixir-cloud-demos`
at `73d6e6b` and `demo-workflows` at `ebf696e`. The services of the
tutorial End to End Across Nodes and the hub of the NVFlare testbed
answered their service info requests on the same day. The facts of [TES
Gateway for ELIXIR-STEERS](steers-tes-gateway.md) were checked on
2026-12-14, against the service info of the gateway and of Conquest.

## Testbeds and demos

The tutorial [End to End Across Nodes](../researchers/tutorial-end-to-end.md)
is the one demo that runs on the live services of the deployment, not
in a repository of its own: you need an LS Login account with compute
access, and the services have no guaranteed uptime.

The two testbeds are not demos of the deployment: their quick starts run
everything on your computer, with stand-ins for real sites and services, and
they say plainly what they have and haven't shown. They are the quickest way
to see how the pieces fit, and they need no account. The NVFlare testbed has
also run over the TES services of two Nodes, run by its maintainers, last
on four sites from the Krini portal (see
[NVFlare Testbed](nvflare-wes-testbed.md#status)). Never use the testbeds
in production or with real data.

The demo `demo-tes-hybrid-cloud` runs on your computer, with local TES
services and a proTES gateway, or against real ones. There is no public
deployment with a guaranteed uptime for it: deploy the services yourself, or
write to
[cloud-service@elixir-europe.org][elixir-on-cloud-email].

The federated analytics demo runs on your computer with `--local`, or
against TES services you deploy yourself, directly or through proTES. It
hasn't been run against a deployed gateway with tokens yet.

## Test data

[`data/`][repo-data] in `elixir-cloud-demos` holds open, synthetic test data
for demos and tests (D4.6): one CSV file per Node, made up by a seeded
random number generator, under CC0 1.0. Its README describes the data sets;
`manifest.json` lists each file with its URL and SHA-256 checksum.

## Retired demos

**Demo 2023-ecp-f2f.** The demo was feature-locked after the meeting, as the
repository's README describes. It needs the proTES image of February 2023,
forks of `cwl-tes` and `py-tes` at fixed commits, and FTP servers with
credentials in the URLs of the task inputs and outputs. proTES 0.3.0 and
later require an access token and refuse tasks with credentials in their URLs
by default (`custom.controllers.post_task.url_credentials`, see the [proTES
configuration](https://protes.readthedocs.io/en/latest/configuration/#tasks)).
For tasks on several TES services through proTES, use
[Run Workflows Across Nodes](../researchers/federated-workflows.md) instead.

**Demo workflows.** Its workflows and run scripts were last changed in 2022. Its run scripts
point to TES services and FTP servers that no longer exist, and to a fork of
`cwl-tes` from 2020. The CWL and Snakemake files may still serve as examples,
but they are not tested against the current products. To run your own
workflow through TES, see [Run workflows through
TES](../partners-and-developers/ga4gh-standards.md#run-workflows-through-tes).

## Add a demo

A demo that is listed as current has:

- a README with a quick start: the commands from a fresh clone to a result,
  and the output that tells that it worked;
- a CI job that runs this quick start on every change;
- a statement of what it has and hasn't been run against.

Propose a new demo, or report one that no longer works, in the
[Discussions][elixir-on-cloud-forum] or in the [issues of this
repository](https://github.com/elixir-cloud-aai/docs/issues).

[gi-44]: <https://github.com/elixir-cloud-aai/generic-issues/issues/44>
[docs-sdk]: <https://biohackeu26-ga4gh-sdk-upgrade.readthedocs.io/en/latest/>
[sdk-release]: <https://github.com/ga4gh/ga4gh-sdk/releases/tag/v0.1.0>
[nvflare-docs]: <https://nvflare-wes-testbed.readthedocs.io/en/v0.2.1/>
[nvflare-release]: <https://github.com/elixir-cloud-aai/nvflare-wes-testbed/releases/tag/v0.2.1>
[nvflare-report]: <https://nvflare-wes-testbed.readthedocs.io/en/v0.2.1/outcomes/report/#runs-from-the-krini-portal>
[sdk-248]: <https://github.com/ga4gh/ga4gh-sdk/pull/248>
<!-- historical -->
[repo-crypt4gh]: <https://github.com/elixir-cloud-aai/protes-middleware-crypt4gh>
[repo-data]: <https://github.com/elixir-cloud-aai/elixir-cloud-demos/tree/main/data>
[repo-f2f]: <https://github.com/elixir-cloud-aai/elixir-cloud-demos/tree/main/demos/2023-ecp-f2f>
[repo-fa]: <https://github.com/elixir-cloud-aai/elixir-cloud-demos/blob/main/demos/federated-analytics/README.md>
[repo-hybrid]: <https://github.com/elixir-cloud-aai/demo-tes-hybrid-cloud>
[repo-nvflare]: <https://github.com/elixir-cloud-aai/nvflare-wes-testbed>
[repo-sdk]: <https://github.com/elixir-cloud-aai/biohackeu26-ga4gh-sdk-upgrade>
[repo-txf]: <https://github.com/elixir-cloud-aai/token-exchange-flow-testbed>
<!-- historical -->
[repo-workflows]: <https://github.com/elixir-cloud-aai/demo-workflows>
