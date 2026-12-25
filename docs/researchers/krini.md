---
last_verified: 2026-12-08
---

# Use Krini

[Krini][krini-repo] is the web portal of ELIXIR On-Cloud, at
**<https://portal.elixir-on.cloud>**. It replaces the TES Dashboard. In
your browser, you log in with [LS Login][ls-login], choose services from
the [Cloud Registry][elixir-cloud-registry], run [GA4GH TES][ga4gh-tes]
tasks and [GA4GH WES][ga4gh-wes] workflows on them with your own access
token, and follow your runs. This page shows how, and says what doesn't
work yet.

!!! info "Which Krini this page describes"
    The portal runs a development version of Krini, not a release: the
    image `docker.io/elixircloud/krini:sha-82aa79b44b962f7291bc6c9d77dd2637dec0e9c7`,
    built from Krini's development branch at commit
    [`82aa79b`](https://github.com/elixir-cloud-aai/krini/commit/82aa79b44b962f7291bc6c9d77dd2637dec0e9c7)
    and deployed on 7 December 2026. This page describes that version.
    Since the last release, 0.1.0 (see its [release
    notes](https://github.com/elixir-cloud-aai/krini/releases/tag/v0.1.0)),
    it adds [examples](#start-from-an-example) that fill the forms,
    [federated learning runs](#run-federated-learning), [workflows from
    I/O Schemas](#run-a-workflow-from-its-io-schema) and the [logs and
    files of runs](#read-the-details-and-outputs-of-a-run). Once the next
    Krini release is tagged and deployed, the portal and this page move to
    it.

Krini's own [documentation](https://krini.readthedocs.io/en/latest/) has a
short user guide, a page about its built-in examples and the guides for
operators and developers; its `latest` version follows Krini's development
branch. The old address `https://krini.rahtiapp.fi` leads to the same
Krini; logging in there takes you to the portal address.

## What works now

| You want to | In Krini | Limits |
|---|---|---|
| Look around | [The task and workflow pages](#find-your-way), without logging in | You see the services, not the forms to run tasks and workflows. |
| Log in and out | [LS Login](#log-in) | No other login provider. |
| Try it out | [Examples that fill the forms](#start-from-an-example) with one click | Only with [compute access](#before-you-start). |
| Run a task | [A form for TES tasks](#run-a-task), with your token | Only with [compute access](#before-you-start). |
| Follow your tasks | [A list of tasks, and the details of each](#follow-your-tasks) | What a service lists depends on the service. |
| Run a workflow | [A form for WES runs](#run-a-workflow) | Three WES services are listed, two of which work from the portal; none runs CWL yet (see [Which WES services you can use](#which-wes-services-you-can-use)). |
| Run federated learning | [A WES run on the NVFlare hub](#run-federated-learning), at four sites | One run at a time on the hub; no download of the model. |
| Follow your workflow runs | [A list of runs, and the details of each](#follow-your-workflow-runs) | As above. |
| Read the logs and outputs of a run | [The details of a run](#read-the-details-and-outputs-of-a-run), with your token | Only your own runs; how much Krini shows depends on the service. |
| Use your token elsewhere | [Copy your access token](#copy-your-access-token) | Only while you are logged in. |

## Before you start

1. **Get an LS Login account.** See the [LS Login and registration
   guide][ls-login-guide]. Krini has no sign-up page of its own.
2. **Get compute access.** You can run tasks and workflows only as a
   member of the LS Login group `ECP_CLN:EOC-Compute`. Apply for it with the application form (see [Apply for compute
   access](index.md#apply-for-compute-access)). Once your application is
   approved, log out of Krini and log in again: tokens that you got before
   the approval don't carry the group.
3. **Check that the service lets you in.** Each TES and WES service decides
   whom it accepts: Krini only offers the forms, and sends your token. The
   TES gateway of the deployment, proTES, accepts the members of
   `ECP_CLN:EOC-Compute` (see [proTES](../operators/services/protes.md#in-the-elixir-on-cloud)).
   For other services, ask their operators, or write to
   [cloud-service@elixir-europe.org][elixir-on-cloud-email].

!!! warning "Synthetic or public data only"
    The deployment is a sandbox for demos and tests (see [Researchers: Start
    Here](index.md)). Don't use Krini with personal or other sensitive data.

### Access tiers

When you log in, Krini derives your tier from your LS Login groups, and
shows it in the menu at the bottom of the sidebar (**User Tier**):

| Tier | Who | What Krini offers |
|---|---|---|
| Admin | Members of `ECP_CLN:ADMIN` | The same forms as Compute; Krini has no admin pages. Only members of `ECP_CLN:EOC-Compute` may run tasks, so admins who run tasks join that group too. |
| Compute | Members of `ECP_CLN:EOC-Compute` | The forms to run tasks and workflows (**Create Task**, **Create Workflow**). |
| User | Everybody else who is logged in | The lists, without the forms. Instead of **Create Task** and **Create Workflow**, Krini shows **Request compute access** (a link, if the deployment set one) or **Compute access required**. |

The tier only decides what Krini's pages offer. The services decide what
your token may do, whatever your tier.

## Find your way

The sidebar on the left has these pages:

- **Services**:
    - **Tasks:** TES tasks, at `/dashboard/tasks`.
    - **Workflows:** WES runs, at `/dashboard/workflows`.
- **About**:
    - **Privacy:** the privacy notice, at `/privacy`: what Krini processes
      and which cookies it sets. Without logging in, Krini sets no cookies,
      unless you start a login or change the sidebar.

The start page, **Dashboard**, links to **Tasks (TES)** and **Workflows
(WES)**. The menu at the bottom of the sidebar shows who is logged in and
has the commands **Copy access token** and **Logout**, or **Login** if you
aren't logged in. The top bar switches between light and dark mode (Krini
keeps your choice), and the button at the top left of the page hides and
shows the sidebar.

## Log in

1. Select **Log in** in the top bar, or **Login** in the menu at the bottom
   of the sidebar.
2. On the login page, select **LS Login**. The page also links to the
   privacy notice.
3. Log in at LS Login with an identity provider of your choice, for example, your
   home organisation, and agree to share your profile with Krini if LS Login
   asks.
4. LS Login sends you back to Krini. The sidebar shows your name; its menu
   shows your email address and your [tier](#access-tiers).

Krini keeps you logged in, and renews your access token in the background
while the page is open. If LS Login can't be reached for a while, Krini
keeps your session and tries again; if LS Login rejects the renewal, Krini
ends the session and you log in again.

To log out, select **Logout** in the menu at the bottom of the sidebar.
Krini ends your session in Krini and at LS Login, and LS Login sends you
back to the start page of the portal.

## Choose a service

On **Tasks** and on **Workflows**, choose a service in the list at the top
right (**Select TES Instance** or **Select WES Instance**). Krini fills the
lists from the Cloud Registry, with the services that are served over
`https`:

- **TES:** services of the types `tes` and `tes-gateway`, for example, the proTES
  gateway (**ELIXIR On-Cloud TES Gateway**), TESK and Funnel.
- **WES:** services of the types `wes` and `wes-gateway`. Krini checks
  each one: it shows its health and the number of workflow types that it
  supports. You can't select a service that is unreachable, and Krini
  leaves out services that answer with an error. **Refresh**, at the top of
  the list, checks them again.

Your tasks run on the service that you choose. proTES forwards each task
to one of the TES services that it knows (see [Which TES services you can
use](index.md#which-tes-services-you-can-use)); the other services run it
themselves.

!!! warning "Krini sends your token to the service that you choose"
    Krini lists every TES and WES service in the Cloud Registry, whether you
    can trust it or not, and doesn't show whether a service is verified.
    Choose only services that you trust: anyone who runs a service that gets
    your token can act as you until the token expires. Check a service in
    the [Cloud Registry][elixir-cloud-registry] first: on the safe side, use
    only services that are both verified and synced (see [Using the Cloud
    Registry](../operators/using-cloud-registry.md#looking-up-services)).

Krini calls the services from your browser. You can't use a service from
Krini, even if it is in the list, if it doesn't accept your token or
doesn't allow requests from the portal's address (CORS); ask its operator.

To see more about a WES service, point at the info icon next to it, which
lists the workflow types and versions that it supports, or select the icon
to open its service info.

!!! tip "Not in the list?"
    Krini shows only the services that are registered in the Cloud Registry.
    To find services and their addresses, see [Using the
    APIs](../partners-and-developers/apis.md#1-find-the-services).

## Start from an example

The fastest way to try Krini: above the forms of **Create Task** and
**Create Workflow**, the buttons next to **Use an example:** fill the form
with a small public example that needs no data of yours. You can submit it
as it is, or change it first. You see the buttons only with [compute
access](#before-you-start), like the forms.

| Form | Button | What it runs |
|---|---|---|
| **Create Task** | **Hello world** | One executor in the image `alpine:3.22` that prints a greeting, the user ID it runs as and the date. Runs on any TES service that can pull images from Docker Hub, for example, the TES gateway. |
| **Create Workflow** | **Nextflow** | [nextflow-io/hello](https://github.com/nextflow-io/hello): says hello in four languages, as four jobs (type `NFL`, version `DSL2`). |
| **Create Workflow** | **Snakemake** | [nathanhaigh/snakemake-hello-world](https://github.com/nathanhaigh/snakemake-hello-world): four small shell jobs (type `SMK`, version `9.17.3`). |
| **Create Workflow** | **WDL** | [openwdl/learn-wdl](https://github.com/openwdl/learn-wdl): greets the name it gets as its input (type `WDL`, version `1.0`). |
| **Create Workflow** | **Federated learning** | The demo job `logreg-fedavg-4` of the NVFlare hub, at four sites (see [Run federated learning](#run-federated-learning)). |

The workflow form offers only the examples whose workflow type and version
the selected WES service runs: **Nextflow**, **Snakemake** and **WDL** on
Conquest, **Federated learning** on the NVFlare hub. The three workflows
run from public GitHub repositories at a fixed commit, which is in their
engine parameters (under **Advanced Configuration**), as Conquest requires.
Krini's page about its [examples][krini-examples] shows each of them in
full.

## Run a task

A TES task runs one or more container images, one after the other. See
[GA4GH TES][ga4gh-tes] for its parts. You need to be logged in with
[compute access](#before-you-start).

1. Open **Tasks** and select **Create Task**.
2. Choose a TES service in **Select TES Instance**, for example, **ELIXIR
   On-Cloud TES Gateway**.
3. Fill in the form, or select **Hello world** next to **Use an example:**
   (see [Start from an example](#start-from-an-example)). Only the image
   and the command of one executor are required:

    | Field | What to enter |
    |---|---|
    | **Name**, **Description** | Free text that helps you find the task later. |
    | **Executors** | One or more containers, run in order; **Add executor** adds one. For each: the **Image** (for example, `alpine:3.20`) and the **Command**, one argument per line (for example, `echo` and `Hello`). **Advanced executor options** has the working directory (**Workdir**), the files for standard input and output (**Stdin**, **Stdout**, **Stderr**), environment variables (**Environment**) and **Ignore error**, to go on with the next executor if this one fails. |
    | **Inputs** | Under **Inputs, outputs, resources and metadata**: files that the service copies into the container before the task starts. For each: the **URL** of the file, or its content inline, the **Path in container**, and the type, `FILE` or `DIRECTORY`. |
    | **Outputs** | Files that the service copies out of the container when the task ends. For each: the **URL** to copy it to, the **Path in container** (or a **Path prefix** with wildcards), and the type. The URL must be a place that the service can write to; ask its operator which ones it supports. |
    | Resources | **CPU cores**, **RAM (GB)** and **Disk (GB)**, **Zones** (comma separated), **Preemptible**, and **Backend parameters** for the service, optionally strict (the task fails if the service doesn't support one). |
    | **Tags** | Names and values, for example, for a project. |
    | **Volumes** | Paths in the container that the executors share. |

4. Select **Submit Task**. Krini shows "Task submitted successfully!" with
   the ID of the new task, or the error of the service. **Reset** clears
   the form.

## Follow your tasks

**Tasks** lists the tasks of the selected service, ten per page, with
their names, states and creation times. You can search them by the
beginning of their names, and filter them by state.

The TES services of the ELIXIR On-Cloud, the gateway (proTES) and the
services of its Nodes, list only your own tasks (see [Access control for
compute](../operators/policies.md#access-control-for-compute)). Services
outside it may list the tasks of all users.

**View Details** opens the details of a task: its state, executors,
inputs and outputs, resources, tags and logs, with the standard output and
standard error of each executor. The details page always shows the task on
the service that you listed it from, so you can reload or bookmark it.

**Cancel**, in the list or on the details page, cancels a task that hasn't
finished; it doesn't remove it from the list.

The states of a task:

| State | Meaning |
|---|---|
| `QUEUED`, `INITIALIZING` | Waiting for resources, or preparing the inputs. |
| `RUNNING` | The executors run. |
| `PAUSED` | Paused by the service. |
| `COMPLETE` | Finished without error. |
| `EXECUTOR_ERROR` | A command of the task failed; see its logs. |
| `SYSTEM_ERROR` | The service failed, not the task. |
| `CANCELING`, `CANCELED` | Being canceled, or canceled. |
| `PREEMPTED` | Stopped because its machine was taken away. |
| `UNKNOWN` | The service doesn't know the task's state. |

## Run a workflow

A WES service runs a whole workflow, for example, in CWL, Nextflow, Snakemake or
WDL, depending on the service. See [GA4GH WES][ga4gh-wes].

### Which WES services you can use

As of 8 December 2026, Krini lists three WES services from the Cloud
Registry, with the workflow types and versions that their service info
names. All three require a token; ask their operators whether they accept
yours (see [Before you start](#before-you-start)):

| Service (name in the list) | Workflow types | From Krini |
|---|---|---|
| **Conquest**, at CERIT-SC (CZ); [registry entry][registry-conquest] | Nextflow (`NFL` `DSL2`), Snakemake (`SMK` `7.32.4`, `9.17.3`), WDL (`1.0`, `1.1`) | Allows requests from the portal. Sends the jobs of its runs through the TES gateway, proTES. |
| **nvflare-wes**, the NVFlare hub at CSC (FI); [registry entry][registry-nvflare-wes] | Federated learning (`NVFLARE` `2.9`; also `FEDAVG` `1.0`) | Allows requests from the portal. Runs only the federated learning jobs that come with the hub (see [Run federated learning](#run-federated-learning)). |
| **WESkit**, at the Berlin Institute of Health (BIH); [registry entry][registry-weskit] | Nextflow (`NFL` `23.04.1`), Snakemake (`SMK` `7.30.2`) | Doesn't allow requests from the portal (CORS) yet, so its lists and forms fail in Krini. |

None runs CWL yet. To run workflows on TES services now, you can also
let a workflow engine send their tasks to a TES service (see [Run Workflows
Across Nodes](federated-workflows.md)).

### Submit a run

With a WES service in the list and [compute access](#before-you-start):

1. Open **Workflows** and select **Create Workflow**.
2. Choose a WES service in **Select WES Instance**. Krini shows the
   workflow types and versions that it supports.
3. Fill in the form, or select one of the buttons next to **Use an
   example:** (see [Start from an example](#start-from-an-example)):

    | Field | What to enter |
    |---|---|
    | **Workflow URL** (required) | The address of the workflow file, for example, on GitHub (use the raw file), or a path within the files that you attach. |
    | **Workflow Type**, **Workflow Type Version** (required) | One of the types and versions that the service supports. |
    | **Workflow Parameters (JSON)** | The inputs of the workflow as a JSON object, for example, `{"input_file": "https://example.com/input.txt"}`. |
    | **Engine Parameters (JSON)**, under **Advanced Configuration** | Settings of the workflow engine, if the service accepts them. |
    | **Tags (Optional)** | Keys and values, for example, for a project. |
    | **Workflow Attachments (Optional)** | Files that the service needs next to the workflow, for example, its other files or a configuration (**Add Files**). |

4. Select **Submit Run**. Krini shows the run ID, or the error of the
   service. **Reset** clears the form.

### Run a workflow from its I/O Schema

!!! note "A proposal in Krini"
    This part is a proposal in Krini
    ([krini#47](https://github.com/elixir-cloud-aai/krini/issues/47)). It
    builds on a development version of [Cloud
    Components](https://github.com/elixir-cloud-aai/cloud-components),
    which Krini's forms are made of, and may change before a Krini release
    has it.

A [GA4GH I/O Schema](https://github.com/elixir-cloud-aai/ga4gh-io-schema)
describes the inputs and outputs of a workflow. For a workflow with one,
Krini shows a form for the inputs instead of **Workflow Parameters
(JSON)**, checks your values as you type, and builds the run request: you
don't need to know the workflow's type, version or parameter names.

Above the form, the panel **Workflow from a tool registry** loads the
workflow and its schema: choose a **Tool registry** of the Cloud Registry,
enter the **Tool ID** and **Version ID**, choose where the schema comes from
(**From the tool registry**, **Upload** or **URL**), and select **Load
workflow**. **Use the demo workflow** enters the demo of the I/O Schema,
and **Use the plain form** goes back to the form above.
[Tutorial: Run a Workflow from Its I/O Schema](tutorial-io-schema.md) walks
you through it, and through the outputs of the run.

## Run federated learning

In federated learning (FL), a model is trained at several sites, each on
its own data, and only the models, not the data, are combined. In Krini,
an FL run is a WES run like any other, on the NVFlare hub (**nvflare-wes**
in **Select WES Instance**). The hub sends the training of each site as a
TES task through the TES gateway, proTES, with your token. Its four sites
are the TESK and Poiesis services of two Nodes: `tesk-fi`, `tesk-cz`,
`poiesis-fi` and `poiesis-cz`, each with its own share of synthetic test
data. [Tutorial: Federated Learning with NVFlare](tutorial-federated-learning.md)
explains the hub and runs it from the command line.

With [compute access](#before-you-start):

1. Open **Workflows** and select **Create Workflow**.
2. Choose **nvflare-wes** in **Select WES Instance**.
3. Select **Federated learning** next to **Use an example:**. It fills in
   the form:

    | Field | Value |
    |---|---|
    | **Workflow URL** | `logreg-fedavg-4`, the name of a job that comes with the hub: a logistic regression model, trained at four sites and averaged (federated averaging). |
    | **Workflow Type**, **Workflow Type Version** | `NVFLARE`, `2.9` |
    | **Workflow Parameters (JSON)** | `{"sites": ["tesk-fi", "tesk-cz", "poiesis-fi", "poiesis-cz"]}` |

    For fewer sites, name two or three of them and choose the job for that
    number: `logreg-fedavg` for two sites, `logreg-fedavg-3` for three.
4. Select **Submit Run**, and follow the run under **Workflows** (see
   [Follow your workflow runs](#follow-your-workflow-runs)) until it is
   `COMPLETE`. Earlier runs of the hub with two sites took about two
   minutes.

The details of the run list its outputs: the final status of the job and
the path of the global model at the hub. Krini can't download the model;
the hub keeps it. The **Workflow URL** in the details shows the job name as
a link, which leads nowhere, as the name is no web address.

!!! warning "Limits of the hub"
    The hub runs one run at a time, for all users. A run must end before
    the access token that Krini sent with it expires (about an hour), as
    the hub can't renew it. See
    [Limits](tutorial-federated-learning.md#limits) in the tutorial.

## Follow your workflow runs

**Workflows** lists the runs of the selected service, ten per page, with
their run IDs and states. **Cancel** stops a run that hasn't finished.

The states are those of WES: `QUEUED`, `INITIALIZING`, `RUNNING`, `PAUSED`,
`COMPLETE`, `EXECUTOR_ERROR`, `SYSTEM_ERROR`, `CANCELING`, `CANCELED`,
`PREEMPTED` and `UNKNOWN` (see [Follow your tasks](#follow-your-tasks) for
what they mean).

### Read the details and outputs of a run

**View Details** opens the details of a run. Like the task details, the
page always shows the run on the service that you listed it from, so you
can reload or bookmark it. The details have these tabs:

- **Overview:** the state of the run and its request (workflow URL, type,
  parameters, engine parameters and tags).
- **Run Log:** the log of the workflow engine.
- **Task Logs:** the jobs of the run, each with its logs. What they hold
  depends on the WES service and on the TES service that ran the job.
  For jobs that went through proTES, the system logs of a job name its
  provenance record, proTES' record of where it routed the job.
- **Outputs:** the outputs of the run, with links to download them where
  the service offers them.

While the run hasn't ended, Krini loads it again from time to time, so
you can follow it; **Refresh** above the run loads it again at once. A log
that the service hasn't written yet shows as not available yet.

Where the logs and outputs are depends on the service, for example, in a
bucket of its object storage. Conquest serves them by `https` addresses of
its own, to the run's owner only, with the owner's token; Krini reads them
with your token. Conquest has no view of other people's runs for
administrators. The NVFlare hub lists the outputs of a run, but serves no
files (see [Run federated learning](#run-federated-learning)).

For runs started from an I/O Schema, Krini finds the schema again by the
run's tags (`io_schema.*`) and uses it to describe the run's outputs.
[Read the logs and provenance of the
jobs](tutorial-io-schema.md#7-read-the-logs-and-provenance-of-the-jobs)
and [Read the outputs](tutorial-io-schema.md#8-read-the-outputs), in the
tutorial, walk you through a run's details.

!!! note "Run details are being reworked"
    How Krini shows logs, provenance records and previews of output files
    (for example, tables and reports) is changing in Krini's development
    version, for example in
    [krini#160](https://github.com/elixir-cloud-aai/krini/issues/160).
    This page says only where to find the logs and outputs, not how each
    file is shown.

## Copy your access token

To use the services outside Krini, for example, with `curl` or the [command
line](cli.md) (see [Using the APIs](../partners-and-developers/apis.md)),
select **Copy access token** in the menu at the bottom of the sidebar.
Krini copies your LS Login access token to the clipboard. proTES accepts
tokens that LS Login issued to Krini.

!!! warning "Keep your token to yourself"
    Anyone with your token can act as you at the services until it expires.
    Don't share it, and don't paste it into chats, issues or files that you
    commit.

The token expires after a while; copy a new one when a service answers
`401 Unauthorized`.

## Troubleshooting

| Message | What to do |
|---|---|
| **Request compute access** or **Compute access required** instead of **Create Task** | You aren't a member of `ECP_CLN:EOC-Compute`. Apply (see [Before you start](#before-you-start)); if you were approved after you logged in, log out and log in again. |
| "Login to fetch TES servers from registry." | The Cloud Registry asked for a login. Log in and open the page again. |
| "Failed to fetch TES servers." or "Failed to load WES instances" | Krini couldn't reach the Cloud Registry. Try again later; for WES, select **Retry**. |
| A WES service is greyed out in the list | The service didn't answer. Select **Refresh** later. |
| "Service Information Unavailable" | The WES service didn't say which workflow types it supports. You can still submit, but check with its operator first. |
| "Identity Provider Error" in the sidebar | Krini couldn't reach LS Login. Select the message to try again. |
| "Invalid state found. State does not match." or "Invalid request parameters found." after login | The login didn't complete. Select **Go to Login** and log in again. |
| A service answers `401` or `403` | You aren't logged in, your token expired, or the service doesn't give you access. Log in again, or ask for access (see [Before you start](#before-you-start)). |

## What's coming

These are planned in the [Krini repository][krini-repo], not available yet:

- For tasks through the proTES gateway: where a task ran
  ([krini#48](https://github.com/elixir-cloud-aai/krini/issues/48)), and
  which gateway plugins to use
  ([krini#49](https://github.com/elixir-cloud-aai/krini/issues/49)).
- Reworked views of the logs, provenance records and output files of a run
  (see [Read the details and outputs of a
  run](#read-the-details-and-outputs-of-a-run)).

## How this page was checked

The maintainer of ELIXIR On-Cloud walked this guide at the live portal
on 2 December 2026
([docs#112](https://github.com/elixir-cloud-aai/docs/issues/112)). The
parts for the Krini version of 7 December 2026, the
[examples](#start-from-an-example), [federated learning
runs](#run-federated-learning) and the [three WES
services](#which-wes-services-you-can-use), were checked on 8 December
2026 against Krini's source code at
[`82aa79b`](https://github.com/elixir-cloud-aai/krini/commit/82aa79b44b962f7291bc6c9d77dd2637dec0e9c7),
the pages of the portal that you see without logging in, the Cloud
Registry and the service info of the WES services. They haven't been
walked at the portal with a logged-in account yet. If something doesn't
match what you see, please tell us in an issue in the [docs
repository](https://github.com/elixir-cloud-aai/docs/issues).

## Getting help

- **Access to services and questions about the deployment:** write to
  [cloud-service@elixir-europe.org][elixir-on-cloud-email].
- **Problems with LS Login itself,** for example, your account: see the [LS
  Login][ls-login] pages.
- **Bugs in Krini:** open an issue in the [Krini repository][krini-repo].
  Report security problems privately instead, as the [security
  policy][security-policy] describes.

[krini-examples]: <https://krini.readthedocs.io/en/latest/user-guide/workflow-examples/>
[krini-repo]: <https://github.com/elixir-cloud-aai/krini>
[ls-login]: <https://www.lifescience-ri.eu/life-science-login/>
[ls-login-guide]: <https://www.lifescience-ri.eu/ls-login-and-registration-guide/>
[registry-conquest]: <https://registry.elixir-on.cloud/dashboard/services/view/SUAP0W>
[registry-nvflare-wes]: <https://registry.elixir-on.cloud/dashboard/services/view/QR0WZ7>
[registry-weskit]: <https://registry.elixir-on.cloud/dashboard/services/view/C81T0W>
[security-policy]: <https://github.com/elixir-cloud-aai/.github/blob/main/SECURITY.md>
