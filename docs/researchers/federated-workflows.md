---
last_verified: null
---

# Run Workflows Across Nodes

This page shows how to run a Snakemake workflow on the TES services of
several Nodes, with the demonstrator `demo-tes-hybrid-cloud`. The workflow
splits into steps that a [GA4GH Task Execution Service][ga4gh-tes] (TES) runs
as tasks. The demonstrator runs it on each TES service in turn, and then on
all of them together through the [proTES](https://protes.readthedocs.io/en/latest/)
gateway, which forwards each task to one of the TES services.

The demonstrator's CI runs it end to end against proTES 0.6.0, not the
current release, and two Funnel instances. Try it on your computer
first, then run it through the deployment's proTES or on your own services.
The services of the deployment have no guaranteed uptime; if one doesn't
answer, write to [cloud-service@elixir-europe.org][elixir-on-cloud-email].
See [Demos](../demos/index.md) for the state of all demos.

!!! note "Cited version"
    Publications cite the release
    [1.0.0](https://github.com/elixir-cloud-aai/demo-tes-hybrid-cloud/releases/tag/1.0.0)
    ([10.5281/zenodo.17038656](https://doi.org/10.5281/zenodo.17038656)),
    which was built for the services of 2023. The steps below follow the
    default branch, which was updated in November 2026; check out the tag
    `1.0.0` only to reproduce the cited version.

## Try it out locally

The directory `local` of the [repository][elixir-cloud-demo-smk] runs all
services on one machine with Docker Compose: two Funnel instances, proTES in
front of them with a stand-in identity provider, and an S3 service. You need
Docker with Compose and access to the internet. From a clone of the
repository:

```bash
docker compose -f local/compose.yaml run --build --rm demo
```

The run ends with `PASSED: the demo ran end to end`. The section "Try it out
locally" of the README has the details and the commands to remove the setup
afterwards. All credentials of the setup are dummy values: use it for tests
only.

## Run it on your services

You need:

- Git, and Conda or Mamba (the README lists all requirements), and `curl`
  and [`jq`](https://jqlang.org/), to read the gateway's address from the
  registry;
- the address of a proTES gateway (`TES_GATEWAY`, without the path of the
  API), and an access token for it: for example, the deployment's proTES
  ([registry entry][registry-protes]; see below for its address), with an
  LS Login access token from Krini (see [Which TES services you can
  use](index.md#which-tes-services-you-can-use));
- the addresses of the TES services that the notebook runs the workflow on
  one by one, and their credentials: the TES services behind your gateway,
  or others that you may use;
- an S3 bucket that the TES services can write to, and its credentials. The
  workflow writes its results there. Snakemake sends the S3 credentials
  with each task, in the environment of its container, so the gateway,
  every TES service that runs a task and the code of the task can read
  them: run only workflow code that you trust, with credentials for this
  bucket only.

To use the deployment's proTES, read its address from the registry's API
(`GET /services/ZNJ5SN`). The command prints it without the path of the
API, ready for `TES_GATEWAY`, or nothing if the address doesn't start with
`https://` or the registry couldn't be read:

```bash
curl -fsS https://elixir-on.cloud/ga4gh/registry/v1/services/ZNJ5SN | jq -r '.url // "" | select(startswith("https://")) | sub("/ga4gh/tes/v1/?$"; "")'
```

Before your token goes into `.env`, check that the address is the one
that the registry's web interface shows for [proTES][registry-protes],
without `/ga4gh/tes/v1`. If the command prints nothing, try again; if it
still prints nothing, don't use the address, and write to
[cloud-service@elixir-europe.org][elixir-on-cloud-email].

Then follow the README of the [repository][elixir-cloud-demo-smk]: install
the Conda environment, create the files `.tes_instances` and `.env` as its
section "Create configuration files" shows, and run the notebook
`demo.ipynb`. The notebook runs the workflow on each TES service in turn, and
then through the gateway, and sends each service only its own credentials.
The file `.env` holds passwords and a token: never commit or share it.

proTES sends each task to one of its TES services at random by default. At
the deployment's proTES, a task can also ask for the TES services nearest to
its input data, or for those with the lowest estimated emissions, first (see
[Routing presets](../operators/services/protes.md#routing-presets)).

## Use your own workflow

Snakemake, Nextflow and `cwl-tes` can send the tasks of any workflow to a TES
service. See [Run workflows through
TES](../partners-and-developers/ga4gh-standards.md#run-workflows-through-tes).

[registry-protes]: <https://registry.elixir-on.cloud/dashboard/services/view/ZNJ5SN>
