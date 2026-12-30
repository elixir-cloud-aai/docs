---
last_verified: null
---

# Researchers: Start Here

This section is for researchers who want to try the federated analytics
blueprint of ELIXIR On-Cloud: run analyses on compute that stays at the
ELIXIR Nodes, and keep sensitive data under the control of its owner.

--8<-- "includes/scope.md"

## What you can try

| Page | What you do | What you need |
|---|---|---|
| [Use Krini](krini.md) | Run TES tasks and WES workflows in your browser, at <https://portal.elixir-on.cloud>, on services from the Cloud Registry, and follow your runs. None of its WES services runs CWL yet. | A web browser, an LS Login account, and compute access to run tasks. |
| [Use the Command Line](cli.md) | Find services in the Cloud Registry, send tasks to a TES service such as proTES, run workflows on a WES service, find workflows in WorkflowHub and look up DRS objects from your terminal with `ga4gh-cli`. | The CLI on your computer (a download, or a container image), and an LS Login access token for services that need a login. |
| [Tutorial: Your First Run in Krini](tutorial-krini.md) | Log in to Krini, run a task and a workflow on demo data, and read the results, step by step. For now, the task part only. | A web browser, an LS Login account, and compute access. |
| [Tutorial: Your First Run from the Command Line](tutorial-cli.md) | Install `ga4gh-cli`, find services, log in with a token, run a task and a workflow on demo data, and read the results, step by step. | Git and Rust on your computer, an LS Login account, and access to a TES and a WES service. |
| [Tutorial: Run a Task on the NL Node (TESP)](tutorial-tesp.md) | Run a task on TESP on SURF Research Cloud, the TES service of the NL Node, from Krini and from your terminal, step by step. TESP isn't behind proTES, and every user can see and cancel your tasks: public or synthetic data only. | A web browser, an LS Login account, and compute access; for part 2, `ga4gh-cli`. |
| [Tutorial: Federated Learning with NVFlare](tutorial-federated-learning.md) | Train a model at the FI and CZ Nodes with NVIDIA FLARE, from your terminal, through the NVFlare hub's WES, step by step. Synthetic data only. | Python or `ga4gh-cli`, an LS Login account, and compute access. |
| [Tutorial: End to End Across Nodes](tutorial-end-to-end.md) | Run tasks at the TESK and Poiesis services of the FI and CZ Nodes and the TESK of the DE Node through proTES, a Nextflow and a WDL workflow on Conquest, and a federated learning run from Krini, all on the live services, with `curl` and `ga4gh-cli`, step by step. | `curl`, `jq` and `ga4gh-cli`, a web browser, an LS Login account, and compute access. |
| [Tutorial: Run a Workflow from Its I/O Schema](tutorial-io-schema.md) | Load a workflow and its GA4GH I/O Schema from the tool registry in Krini, fill in the generated form, run it on Conquest, and read its outputs by their titles, step by step. | A web browser, an LS Login account, and compute access. |
| [Choose Where Your Jobs Run](routing.md) | Tell the proTES gateway which TES services to try first, for example, those nearest to your input files: from the command line, from Nextflow, or for a workflow run on Conquest. | Compute access, and `ga4gh-cli` or Nextflow. |
| [Run Workflows Across Nodes](federated-workflows.md) | Run a Snakemake workflow on the TES services of several Nodes, through the proTES gateway. | A Python environment on your computer, and access to proTES or other TES services. |
| [Sensitive Data in a Secure Processing Environment](spe-with-weskit.md) | Run workflows on sensitive data that you never see, and read the results. | An LS Login account and permission from the operator of the environment. |
| [Crypt4GH with proTES](crypt4gh-with-protes.md) | Process Crypt4GH-encrypted files in a secure container. Needs an unreleased proTES branch until the Crypt4GH plugin for current proTES is released. | Docker and three virtual machines. |
| [Run Interactive Services on TES](../tutorials/tes-services/interactive_services_tes.md) | Run RStudio, JupyterLab or Atlas with OMOP demo data as TES tasks, and open them in your browser. Synthetic data only. | A virtual machine with a public host name and an open HTTPS port, and a TES service. |

## Before you start

1. Get an [LS Login](https://www.lifescience-ri.eu/life-science-login/)
   account. It is the identity provider of the deployment.
2. Become a member of the LS Login group `ECP_CLN:EOC-Compute`, which
   gives access to the compute services of the deployment (see [Apply for
   compute access](#apply-for-compute-access)).
3. Choose a page above and follow its steps.

## Apply for compute access

Members of the LS Login group `ECP_CLN:EOC-Compute` can run tasks and
workflows on the compute services of the deployment, for example, through Krini or
proTES. To become a member:

1. Open the [application form][eoc-compute-form] and log in with LS Login.
2. Fill in your affiliation and the reason for access, that is, what you want
   to run. If you aren't a member of the ELIXIR community in LS Login yet,
   the form asks you to apply for that too.
3. Submit the form. You get an e-mail that your application was received.
4. Wait for the e-mail that your application was approved. The admins of
   the deployment review each application by hand.
5. Log out of Krini and log in again: tokens that you got before the
   approval don't carry the group. Other clients carry it only if their
   LS Login registration releases the group; ask their operators.

If you don't hear back within a week, write to
[cloud-service@elixir-europe.org][elixir-on-cloud-email].

!!! warning "Synthetic or public data only"
    Membership gives access to a sandbox for demos and tests. Don't use it
    with personal or other sensitive data.

[eoc-compute-form]: <https://signup.aai.lifescience-ri.eu/registrar/?vo=elixir&group=ECP_CLN%3AEOC-Compute>

## Which TES services you can use

Send your tasks to the TES gateway of the deployment,
[proTES](../operators/services/protes.md), with an LS Login access token.
The address of its TES API, its version and its environment are in its
entry in the Cloud Registry ([registry entry][registry-protes], ID
`ZNJ5SN`). The registry's API returns the address as `url` of `GET
/services/ZNJ5SN`; this command prints it, or nothing if it doesn't start
with `https://` or the registry couldn't be read:

```bash
curl -fsS https://elixir-on.cloud/ga4gh/registry/v1/services/ZNJ5SN | jq -r '.url // "" | select(startswith("https://"))'
```

Send your token to the address only if it is the same that the registry's
web interface shows for [proTES][registry-protes]. If the command prints
nothing, try again; if it still prints nothing, tell us (see the end of
this page).

proTES forwards each task to one of the TES services that it knows (see
[proTES](../operators/services/protes.md#in-the-elixir-on-cloud)); its
service info lists them under `backends`:

- the TESK ([registry entry][registry-tesk-fi]) and the Poiesis
  ([registry entry][registry-poiesis-fi]) of the FI Node, at CSC;
- the TESK ([registry entry][registry-tesk-cz]) and the Poiesis
  ([registry entry][registry-poiesis-cz]) of the CZ Node, at CERIT-SC;
- since 3 December 2026, the TESK of the DE Node, at BIH;
- since 11 December 2026, the TESK that JAN DIGITRUST operates ([registry
  entry][registry-tesk-jd]).

proTES picks one at random. To prefer the TES services with the lowest
estimated emissions, or those nearest to your input data, set the tag
`gateway.pipeline` of your task to `green` or `locality` (see [Choose Where
Your Jobs Run](routing.md)).

proTES calls the TESKs with a token of its own LS Login client and the
Poiesis instances with an API key of its own, not with your token. Get
your token from [Krini](krini.md#copy-your-access-token): proTES accepts
tokens that LS Login issued to Krini.

Since 3 December 2026, proTES also tells the Nodes who submitted each task, for
accounting and audit: your pseudonymous LS Login identifier (`sub`), its
issuer and the client that you used, for example, Krini; never your name,
e-mail address or groups. If a service, such as a workflow engine, submits
a task for you, it is the identifier that the service names for you, with
the service's issuer and client. What it passes, to whom and why is in [Identity of submitters at the
Nodes](../operators/policies.md#identity-of-submitters-at-the-nodes).

You can also send tasks directly to the TES services of the Nodes that
require LS Login tokens. Find them, and their addresses, in the Cloud
Registry (see [Using the
APIs](../partners-and-developers/apis.md#1-find-the-services)).

!!! warning "Send your token only to services that you trust"
    Anyone who runs a service that receives your token can act as you until
    the token expires. Before you send it to a TES service, check that the
    service is verified in the Cloud Registry (see [Verified
    services](../operators/using-cloud-registry.md#verified-services)) and
    that you trust its operator.

## Where to go next

- The tasks and the API of a TES service: [GA4GH
  TES][ga4gh-tes] and the [proTES docs](https://protes.readthedocs.io/en/latest/).
- Workflow engines that can send their tasks to a TES service: [Run
  workflows through TES](../partners-and-developers/ga4gh-standards.md#run-workflows-through-tes).
- Questions: the [Discussions][elixir-on-cloud-forum] or the [About](../about.md)
  page.

[registry-poiesis-cz]: <https://registry.elixir-on.cloud/dashboard/services/view/5OW5HQ>
[registry-poiesis-fi]: <https://registry.elixir-on.cloud/dashboard/services/view/I818QU>
[registry-protes]: <https://registry.elixir-on.cloud/dashboard/services/view/ZNJ5SN>
[registry-tesk-cz]: <https://registry.elixir-on.cloud/dashboard/services/view/21CCTS>
[registry-tesk-fi]: <https://registry.elixir-on.cloud/dashboard/services/view/PQNXO9>
[registry-tesk-jd]: <https://registry.elixir-on.cloud/dashboard/services/view/N27TBG>
