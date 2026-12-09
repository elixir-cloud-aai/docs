# NVFlare Testbed

The [NVFlare on WES and TES testbed][repo] runs a federated learning job
with [NVIDIA FLARE](https://github.com/NVIDIA/NVFlare) through a [GA4GH
WES][ga4gh-wes], with one [GA4GH TES][ga4gh-tes] task per site for the
learning clients. The sites train a model on their own data, and the
federated model beats the models trained at either site alone. The testbed
also evaluates the ways to do this, and lists the shortcuts it takes.

## Status

The testbed has run on two Nodes. On 2026-11-24, run `ae7742f2` trained the
model over the TESK of the FI Node, on Rahti at CSC, and the TESK of the CZ
Node, at CERIT-SC. Both TES checked the LS Login access token that came with
each task. The run ended `COMPLETE`, and the federated model reached a
holdout accuracy of 0.975, the same as in the testbed's simulator. What ran,
the evidence, and what it does and doesn't show are in the testbed's
[Report][docs-report]; the raw rows are in [Results][docs-results].

Later runs went through the [proTES](../operators/services/protes.md)
gateway, with the token of the user who started them, and on Poiesis as a
second TES implementation. On 2026-12-02, run `af5882fa`, started from the
[Krini portal](https://portal.elixir-on.cloud), trained the model on four
sites: tesk-fi and tesk-cz, the TESK of the FI and CZ Nodes, and poiesis-fi
and poiesis-cz, their Poiesis. Each site had its own share of the synthetic
data. The run ended `COMPLETE`, and the federated model reached a holdout
accuracy of 1.000, against 0.825 to 0.925 for the models trained at any one
site alone (see [Runs from the Krini portal][docs-krini-runs]).

[Release 0.2.1][release], of 2026-12-07, is the current release: it records
these runs, and its Helm chart for the hub accepts the release tags of the
image. Its image, for all participants, is
`docker.io/elixircloud/nvflare-wes-testbed:0.2.1` (see the [release
notes][docs-release] and the [docs of the release][docs-v021]).

!!! warning "A sandbox, never for production or real data"
    All TES of the runs on real Nodes are run by the testbed's
    maintainers, and the model and the data are toys. The testbed takes
    every shortcut it can: see its [Limitations][docs-limitations] and
    [shortcuts][docs-shortcuts]. Use synthetic or public data only.

## Try it on your computer

The quick start runs the whole testbed on one computer, with two local
[Funnel](../operators/services/funnel.md) instances as the sites. It needs
Docker with Compose, on Linux, and nothing else: no Python, no free ports,
no account. Follow the [quick start of the README][repo-quick-start]; the
[installation guide][docs-installation] lists the requirements.

The Funnel containers get the Docker socket of your computer, to start the
containers of the tasks. Access to the Docker socket amounts to full control
of the computer, so run the testbed in a virtual machine or on a Docker host
that you can throw away, and read the repository's
[`compose.yaml`](https://github.com/elixir-cloud-aai/nvflare-wes-testbed/blob/v0.2.1/compose.yaml)
before you start.

To send the tasks through the [proTES](../operators/services/protes.md)
gateway, with each task pinned to the TES of its site, see test
[T4][docs-t4]. The repository's CI runs the quick start and most other
tests on every change.

## Where to go next

- Start a run on the deployed hub yourself, as a member of
  `ECP_CLN:EOC-Compute`: [Tutorial: Federated Learning with
  NVFlare](../researchers/tutorial-federated-learning.md).
- All tests, and their results: [Tests][docs-tests].
- The options that were evaluated, and the recommendation:
  [Options][docs-options].
- To run the testbed on real sites, or to take part as a Node operator:
  [Real sites][docs-real-sites].

[docs-installation]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/setup/installation/>
[docs-limitations]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/outcomes/report/#limitations>
[docs-options]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/testbed/options/>
[docs-real-sites]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/setup/real-sites/>
[docs-krini-runs]: <https://nvflare-wes-testbed.readthedocs.io/en/v0.2.1/outcomes/report/#runs-from-the-krini-portal>
[docs-release]: <https://nvflare-wes-testbed.readthedocs.io/en/v0.2.1/releases/0.2.1/>
[docs-report]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/outcomes/report/>
[docs-results]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/outcomes/results/>
[docs-shortcuts]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/testbed/shortcuts/>
[docs-t4]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/tests/t4-protes/>
[docs-tests]: <https://nvflare-wes-testbed.readthedocs.io/en/stable/tests/>
[docs-v021]: <https://nvflare-wes-testbed.readthedocs.io/en/v0.2.1/>
[release]: <https://github.com/elixir-cloud-aai/nvflare-wes-testbed/releases/tag/v0.2.1>
[repo]: <https://github.com/elixir-cloud-aai/nvflare-wes-testbed>
[repo-quick-start]: <https://github.com/elixir-cloud-aai/nvflare-wes-testbed/blob/v0.2.1/README.md#quick-start>
