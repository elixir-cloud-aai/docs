---
last_verified: 2026-12-02
---

# Tutorial: Your First Run in Krini

## Synopsis

This tutorial takes you from your first login to the results of your first
analysis in [Krini][krini-repo], the web portal of ELIXIR On-Cloud. You run
two jobs:

- **Part 1:** a [GA4GH TES][ga4gh-tes] task that counts the lines, words
  and characters of a small text file.
- **Part 2:** a small [Snakemake](https://snakemake.github.io/) workflow,
  on the [GA4GH WES][ga4gh-wes] service Conquest, that writes a greeting in
  four languages into four files. Conquest sends the jobs of the workflow
  through the TES gateway of the deployment, proTES, to the TES services of
  the Nodes.

It takes about 30 minutes, and you need nothing but a web browser.

The tutorial uses a demo file of this documentation and an example
workflow that Krini offers. Each step does one thing and links to the
[Krini user guide](krini.md), which explains every field, button and
message; this page doesn't repeat it.

!!! note "Development version of Krini"
    The portal at <https://portal.elixir-on.cloud> runs a development
    version of Krini after 0.1.0, as the [Krini user guide](krini.md)
    describes. Part 2 uses an example of the workflow form, which Krini
    0.1.0 doesn't have.

!!! warning "Synthetic or public data only"
    The deployment is a sandbox for demos and tests. The demo file and the
    workflow are public; don't use Krini with personal or other sensitive
    data.

## 1. Before you start

You need:

- **An LS Login account.** See [Before you start](krini.md#before-you-start)
  in the user guide.
- **Compute access,** that is, membership in the LS Login group
  `ECP_CLN:EOC-Compute`: Krini offers the task and workflow forms to its
  members, and the TES gateway of the deployment, proTES, and the WES
  service Conquest accept their tokens (see [Before you
  start](krini.md#before-you-start)).

Krini shows the services of the Cloud Registry, but doesn't give you access
to them. To ask for other services that you can use, write to
[cloud-service@elixir-europe.org][elixir-on-cloud-email] and say that you
want to follow this tutorial.

What you run:

| What | What it is |
|---|---|
| [`LICENSE`](https://raw.githubusercontent.com/elixir-cloud-aai/docs/main/LICENSE) of this documentation | The text file that the task of part 1 counts. |
| [nathanhaigh/snakemake-hello-world](https://github.com/nathanhaigh/snakemake-hello-world) | The Snakemake workflow of part 2, at a fixed commit: the example **Snakemake** of Krini's workflow form. |

## 2. Log in

1. Open <https://portal.elixir-on.cloud> in your browser.
2. Log in with LS Login, as [Log in](krini.md#log-in) describes.

**Check:** the sidebar shows your name. Its menu shows your email address
and **User Tier : Compute** (or **Admin**); with **User**, you can't run the
task yet (see [Access tiers](krini.md#access-tiers)).

## Part 1: Run a task

A TES task runs a command in a container. Here, the command is `wc`, and the
service copies the text file into the container before the command starts.

### 3. Choose a TES service

1. Open **Tasks** in the sidebar.
2. Choose **ELIXIR On-Cloud TES Gateway** (proTES), or another TES service
   that you got access to, in **Select TES Instance** (see [Choose a
   service](krini.md#choose-a-service)).

**Check:** the list below shows the tasks that the service returns, or
none. proTES returns only your own tasks; other services may also return
the tasks of other users.

### 4. Create the task

1. Select **Create Task**.
2. Fill in the form with these values, and leave the other fields empty
   (see [Run a task](krini.md#run-a-task) for all fields):

    | Field | Value |
    |---|---|
    | **Name** | `count-words` |
    | **Executors** › **Image** | `alpine:3.20` |
    | **Executors** › **Command** | `wc` on the first line, `/data/LICENSE` on the second |
    | **Inputs** › **URL** | `https://raw.githubusercontent.com/elixir-cloud-aai/docs/main/LICENSE` |
    | **Inputs** › **Path in container** | `/data/LICENSE` |
    | **Inputs** › type | `FILE` |

    **Inputs** is under **Inputs, outputs, resources and metadata**.

3. Select **Submit Task**.

**Check:** Krini shows "Task submitted successfully!" and the ID of the new
task. Note it.

!!! tip "If the service can't fetch the input"
    Not every TES service can fetch files from an `https` address. If the
    task ends in `SYSTEM_ERROR`, create it again without the input, with the
    commands `echo` and `Hello`. That checks everything else.

### 5. Follow the task and read the result

1. Open **Tasks** again. Your task is in the list with its state (see
   [Follow your tasks](krini.md#follow-your-tasks) for what the states
   mean).
2. Wait until the state is `COMPLETE`. Tasks first wait in `QUEUED` until the
   service has resources; this can take a few minutes.
3. Select **View Details** and read the standard output in the logs of the
   task.

**Result:** the standard output of `wc`, the numbers of lines, words and
characters of the file:

```text
      121      1066      7048 /data/LICENSE
```

The numbers change if the file changes. If the state is `EXECUTOR_ERROR` or
`SYSTEM_ERROR`, read the logs and see
[Troubleshooting](krini.md#troubleshooting).

!!! tip "Result files"
    This task writes its result to the standard output only. Tasks that
    write result files need **Outputs**, with an address that the service
    can write to (see [Run a task](krini.md#run-a-task)). Part 2 gets
    result files through WES instead.

## Part 2: Run a workflow

A WES service runs a whole workflow. Here, the service is Conquest, at the
CZ Node, and the workflow is
[nathanhaigh/snakemake-hello-world](https://github.com/nathanhaigh/snakemake-hello-world),
in Snakemake: it writes `Bonjour, World!`, `Ciao, World!`, `Hello, World!`
and `Hola, World!` into four files, one job per file. Conquest sends the
four jobs through proTES to the TES services of the Nodes.

### 6. Choose the WES service

1. Open **Workflows** in the sidebar.
2. Choose **Conquest** in **Select WES Instance** (see [Choose a
   service](krini.md#choose-a-service)). Krini sends your token to the
   service that you choose: choose only a service that you trust.

**Check:** the list below shows the runs that you started on Conquest
before, or none. Conquest shows only your own runs.

### 7. Start the workflow

1. Select **Create Workflow**.
2. Next to **Use an example**, select **Snakemake**. Krini fills in the
   form (see [Run a workflow](krini.md#run-a-workflow) for all fields):

    | Field | Value |
    |---|---|
    | **Workflow URL** | `https://github.com/nathanhaigh/snakemake-hello-world` |
    | **Workflow Type** | `SMK` |
    | **Workflow Type Version** | `9.17.3` |
    | **Workflow Parameters (JSON)** | `{}`: the workflow has no inputs. |
    | **Engine Parameters (JSON)**, under **Advanced Configuration** | `{"revision": "225cc26bdb097d8deb060306e64c24adbc8ccffc"}`: the commit of the workflow to run. |

    Conquest runs workflows from public GitHub repositories, at a full
    commit. Krini offers the example only for services that run Snakemake
    9.17.3.

3. Select **Submit Run**.

**Check:** Krini shows the run ID. Note it.

### 8. Follow the run

1. Open **Workflows** again. Your run is in the list with its state (see
   [Follow your workflow runs](krini.md#follow-your-workflow-runs)).
2. Wait until the state is `COMPLETE`. This usually takes a few minutes,
   and longer if the TES services are busy.

The four jobs of the workflow belong to Conquest, which sent them to
proTES, not to you: they don't show in your list of tasks. You follow
them in the details of the run.

### 9. Read the result

In the list of runs, select **View Details** for your run (see [Read the
details and outputs of a
run](krini.md#read-the-details-and-outputs-of-a-run)).

**Result:** the state is `COMPLETE`, the **Run Log** shows the log of
Snakemake, and the **Task Logs** list the four jobs (see [Logs, previews
and provenance of a run](krini.md#logs-previews-and-provenance-of-a-run)).
The outputs list the four files:

```text
Bonjour/world.txt
Ciao/world.txt
Hello/world.txt
Hola/world.txt
```

Conquest serves each as an `https` address of its own, to you only, with
your token: download a file with the download that Krini offers next to
it. `Hello/world.txt` holds one line:

```text
Hello, World!
```

If the state is `EXECUTOR_ERROR` or `SYSTEM_ERROR`, the run log and the
task logs say why. Conquest keeps the files of a run for a limited time
only, and deletes them afterwards.

## 10. Clean up

- Log out of Krini (see [Log in](krini.md#log-in)).

## Where to go next

- Run your own task or workflow: the [Krini user guide](krini.md) explains
  all fields, and [GA4GH TES][ga4gh-tes] and [GA4GH WES][ga4gh-wes] the
  APIs.
- Do the same from your terminal: [Tutorial: Your First Run from the Command
  Line](tutorial-cli.md).
- Run a workflow on the TES services of several Nodes: [Run Workflows
  Across Nodes](federated-workflows.md).

## How this tutorial was tested

The maintainer of ELIXIR On-Cloud walked this tutorial at the live portal
on 2 December 2026
([docs#112](https://github.com/elixir-cloud-aai/docs/issues/112)). Part 2
was rewritten on 7 December 2026 for the Snakemake example on Conquest,
instead of a CWL workflow that no WES service of the deployment runs
([docs#269](https://github.com/elixir-cloud-aai/docs/issues/269)): its
values are those of Krini's example and its result follows the workflow and
Conquest's documentation; the rewritten part 2 hasn't been walked at the
portal yet. The same example ran `COMPLETE` on Conquest through proTES on
4 December 2026. If you follow this tutorial, please tell us what didn't work: in the
[Discussions][elixir-on-cloud-forum] or in an issue in the [docs
repository](https://github.com/elixir-cloud-aai/docs/issues).

[krini-repo]: <https://github.com/elixir-cloud-aai/krini>
