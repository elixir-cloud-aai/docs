---
last_verified: null
---

# Choose Where Your Jobs Run

The gateway of ELIXIR On-Cloud, [proTES](../operators/services/protes.md),
sends each of your jobs to a TES service at one of the Nodes. This page
shows how to tell it which services to try first: from the command line, from
Nextflow, or for a whole workflow run on Conquest. If you don't care where
your jobs run, you don't need this page.

## Before you start

- You need an LS Login account with compute access, and an access token (see
  [Researchers: Start Here](index.md#before-you-start)).
- For the command line, install and configure `ga4gh-cli` (see [Use the
  Command Line](cli.md)). The commands below use release 0.1.0.

## What you can choose

You choose with a tag, `gateway.pipeline`, on your job or your workflow run:

| Tag value | The gateway tries first |
|---|---|
| no tag (default) | any TES service, in random order |
| `green` | the TES services with the lowest estimated emissions (CO2e) |
| `locality` | the TES services nearest to the input files of the job |

The tag sets an order, not a limit: if the gateway can't reach the first TES
service, or the service answers that it is unavailable, the next one gets the
job. How the gateway ranks the services, and the limits of
both choices, are in [Routing
presets](../operators/services/protes.md#routing-presets).

## What data locality does and doesn't do

With `locality`, the gateway looks up where the servers of your input files
are, and prefers the TES services close to them. Your data then has a shorter
way to travel. The choice doesn't:

- **move, copy or cache data.** The job still downloads its inputs.
- **keep data at a site.** The job can still run elsewhere. To allow only
  certain TES services, pin the job (see [Pinning tasks to a TES
  instance][protes-pinning] in the proTES docs).
- **work for every input.** The gateway can only locate files on public
  servers, for example, with `https` addresses, not files in buckets
  (`s3://`). If it can't locate any input of a job, the order is random.
- **see the original files of a workflow.** Workflow engines often copy the
  inputs to a storage of their own first. The gateway sees only the copies
  (see [Nextflow](#from-nextflow) and
  [Conquest](#for-a-workflow-run-on-conquest) below).

So `locality` is meant above all for single jobs that read large files from a
public server.

## From the command line

Add the tag to the file that describes your job, for example, `task.json`:

```json
{
  "name": "checksum",
  "tags": {"gateway.pipeline": "locality"},
  "inputs": [
    {"url": "https://<HOST>/<FILE>", "path": "/data/input"}
  ],
  "executors": [
    {"image": "alpine:3.22", "command": ["sha256sum", "/data/input"]}
  ]
}
```

`<HOST>` and `<FILE>` are the server and the path of a public file. Then send
the job, and look at it once it is created:

```sh
TASK_ID=$(ga4gh-cli tes create task.json)
ga4gh-cli tes get "$TASK_ID" BASIC
```

The gateway adds tags of its own to the job. Two of them show what happened:
`gateway.pipeline_source` is `preset:locality`, and `gateway.backend` is the
address of the TES service that got the job. If you misspell the value, the
gateway refuses the job with `400 Bad Request`.

Other TES clients, such as `curl`, send the same JSON.

## From Nextflow

If you run Nextflow yourself and send its jobs to the gateway with the
[`nf-ga4gh` plugin](https://github.com/nextflow-io/nf-ga4gh), set the tag in
`nextflow.config`. All jobs of the run then carry it:

```groovy
tes {
    tags = ['gateway.pipeline': 'green']
}
```

The TES services must be able to read and write Nextflow's work directory: ask
their operators which storage they can reach.

Write the tags as a map in square brackets, as above: with a `tags { … }`
block, some Nextflow versions refuse the dot in the name of the tag.

Prefer `green` here. Nextflow copies input files from other servers to its
work directory first, and the jobs read the copies. With a work directory in
a bucket (`s3://`), `locality` therefore gives the random order.

## For a workflow run on Conquest

[Conquest][registry-conquest] runs your workflow and sends its jobs through
the gateway. Set the tag on the run, and Conquest copies it to every job of
the run. With the command line, use `--tag`, for example, with the workflow
of the [end-to-end
tutorial](tutorial-end-to-end.md#8-start-a-nextflow-workflow-with-the-cli):

```sh
ga4gh-cli wes run https://github.com/nextflow-io/hello \
  --type NFL --type_version DSL2 \
  --engine nextflow --engine_version 24.10.4 \
  --engine_parameter revision=3c2cdc9823c2b4636e5e3e73e223878099ff5dc9 \
  --tag gateway.pipeline=green
```

With `curl`, add the form field `tags` to the request, for example,
`--form-string 'tags={"gateway.pipeline": "green"}'`.

Check the spelling: Conquest doesn't check the value, and the gateway refuses
the jobs of the run if it doesn't know it.

!!! note "Data locality for runs on Conquest"
    Conquest first copies the inputs of a run to its own storage, at the CZ
    Node, and the jobs read them from there. For these runs, `locality` can
    only mean "near that storage", wherever your original files are.

To see where the jobs of a run went, read their provenance records (see [Read
the logs and provenance of the
jobs](tutorial-io-schema.md#7-read-the-logs-and-provenance-of-the-jobs)).

## What's next

- [Routing presets](../operators/services/protes.md#routing-presets): how the
  gateway ranks the TES services, and the limits of both presets.
- [Routing results](../demos/steers-tes-gateway.md#routing-results): how both
  presets compared with the random order.
- [Offer routing presets](../operators/services/protes.md#offer-routing-presets):
  for operators who want the same at a gateway of their own.
- Questions: the [Q&A forum][elixir-on-cloud-forum], or
  [cloud-service@elixir-europe.org][elixir-on-cloud-email].

[protes-pinning]: <https://protes.readthedocs.io/en/v0.12.0/plugins/#pinning-tasks-to-a-tes-instance>
[registry-conquest]: <https://registry.elixir-on.cloud/dashboard/services/view/SUAP0W>
