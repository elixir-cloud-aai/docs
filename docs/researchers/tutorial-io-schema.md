---
last_verified: null
---

# Tutorial: Run a Workflow from Its I/O Schema

## Synopsis

This tutorial runs a workflow in [Krini][krini-repo] without writing its
parameters by hand. The workflow comes with a [GA4GH I/O
Schema][io-schema-repo], which describes its inputs and outputs. Krini
reads the schema from the tool registry of ELIXIR On-Cloud, shows a form
for the inputs, builds the [GA4GH WES][ga4gh-wes] run request, and later
shows the logs of the run and of its jobs, the provenance of the jobs, and
the outputs of the run by their titles. The run goes to Conquest, the
WES service of the CZ Node at CERIT-SC, which sends the jobs of the workflow
to TES services. It takes about 20 minutes, and you need nothing but a web
browser.

The flow uses only deployed services: the workflow and its schema are in
the TRS-Filer of ELIXIR On-Cloud, the form comes from Krini, and the run
happens on Conquest. The [I/O Schema proposal][io-schema-repo] has a demo
of the same flow that runs on one computer; this page is the same flow on
the real stack.

!!! note "Development version of Krini"
    The forms from I/O Schemas are new in Krini and not yet part of a Krini
    release: <https://portal.elixir-on.cloud> runs a development version of
    Krini that has them (Krini issues
    [krini#47](https://github.com/elixir-cloud-aai/krini/issues/47) and
    [krini#132](https://github.com/elixir-cloud-aai/krini/issues/132)).
    Details may change before the release.

!!! warning "Synthetic or public data only"
    The deployment is a sandbox for demos and tests. The demo file is
    public; don't use Krini with personal or other sensitive data.

## 1. Before you start

You need:

- **An LS Login account** and **compute access,** that is, membership in
  the LS Login group `ECP_CLN:EOC-Compute`. See [Before you
  start](krini.md#before-you-start) in the Krini user guide.
- **Access to Conquest,** the WES service of the CZ Node ([registry
  entry][registry-conquest]). Conquest accepts
  the members of `ECP_CLN:EOC-Compute`. If it answers `401` or `403`, write
  to [cloud-service@elixir-europe.org][elixir-on-cloud-email].

## 2. What the I/O Schema says

An I/O Schema is a JSON Schema with a few extra keywords
(`x-ga4gh-...`). It lists the inputs and outputs of a workflow with their
titles, descriptions, types and allowed values, says which file formats and
URI schemes a file may have, and gives hints for forms and viewers. It also
names the workflow: its type, version and place in a tool registry. See the
[I/O Schema documentation][io-schema-docs] for the profile.

This tutorial uses the demo workflow of the I/O Schema proposal, published
in the tool registry of ELIXIR On-Cloud (TRS-Filer, **ELIXIR On-Cloud Tool
Registry** in the Cloud Registry) as the tool `ga4gh-io-schema-demo`,
version `1.0.0`. It is a WDL 1.1 workflow that filters aligned reads (BAM) by
mapping quality and flags, sorts and indexes them, and reports statistics
before and after filtering. Its schema, `ga4gh-io.schema.json` next to the
workflow, declares:

| | Name | Title in the form | What it is |
|---|---|---|---|
| Input | `reads` (required) | **Aligned reads (BAM)** | A BAM file, by an `https` or `s3` URL. The schema proposes a small public test file as an example. |
| Input | `min_mapq` | **Minimum mapping quality** | A whole number from 0 to 60, as a slider; reads with a lower mapping quality are removed. Default 0, which keeps all reads. |
| Input | `read_filter` | **Read filter** | Which reads to keep besides the mapping quality: `none`, `proper_pairs` or `primary_only`, as radio buttons. Default `none`. |
| Output | `filtered_bam` | **Filtered reads (BAM)** | The filtered reads, sorted by coordinate. |
| Output | `filtered_bam_index` | **Index of the filtered reads (BAI)** | The index of the filtered reads. |
| Output | `report` | **Alignment report (HTML)** | Statistics of the reads before and after filtering, with the hint to show it in an HTML viewer. |

You can read the tool and its schema in the tool registry. Its entry in
the Cloud Registry ([ELIXIR On-Cloud Tool Registry][registry-trs-filer],
ID `EJW598`) holds the address of its TRS API, `<TRS API>`; the tool
version and its schema are at:

```text
<TRS API>/tools/ga4gh-io-schema-demo/versions/1.0.0
<TRS API>/tools/ga4gh-io-schema-demo/versions/1.0.0/WDL/descriptor/ga4gh-io.schema.json
```

To read both from a terminal (Bash and `curl`, with Python 3 to read the
address from the registry's API):

```bash
TRS="$(curl -fsS https://elixir-on.cloud/ga4gh/registry/v1/services/EJW598 | python3 -c 'import json, sys; print(json.load(sys.stdin)["url"])')"
curl -fsS "$TRS/tools/ga4gh-io-schema-demo/versions/1.0.0"
curl -fsS "$TRS/tools/ga4gh-io-schema-demo/versions/1.0.0/WDL/descriptor/ga4gh-io.schema.json"
```

The second answer holds the schema as text, in `content`.

## 3. Log in and choose Conquest

1. Open <https://portal.elixir-on.cloud> and log in with LS Login (see [Log
   in](krini.md#log-in)).
2. Open **Workflows** and select **Create Workflow**.
3. Choose **Conquest** in **Select WES Instance** (see [Choose a
   service](krini.md#choose-a-service)). Choose only a service that you
   trust: Krini sends it your token.

**Check:** the sidebar menu shows **User Tier : Compute** (or **Admin**),
and Krini shows the workflow types of Conquest, among them `WDL`. Without
logging in, or without compute access, the page shows no form, only
**Log in** with compute access to submit workflows.

## 4. Load the workflow and its schema

Above the form, the panel **Workflow from a tool registry** loads a
workflow with its schema. Krini shows it only if the Cloud Registry lists a
tool registry.

1. In **Tool registry**, choose **ELIXIR On-Cloud Tool Registry**.
2. Select **Use the demo workflow**. Krini enters the **Tool ID**
   `ga4gh-io-schema-demo` and the **Version ID** `1.0.0`. You can also type
   them in.
3. Leave **I/O Schema** at **From the tool registry**: Krini takes the
   schema file that the tool registry lists next to the workflow.
4. Select **Load workflow**.

**Check:** the form below shows the three inputs of [step
2](#2-what-the-io-schema-says) with their titles and descriptions, and the
workflow that will run: type `WDL`, version `1.1`, and its URL. If Conquest
didn't run that type or version, the form would say so.

!!! tip "Other sources of a schema"
    **Upload** takes a schema file from your computer (JSON, at most 1 MiB),
    and **URL** a schema at an `https` address that your browser may fetch
    from Krini. Such a schema can name the tool and version itself; leave
    **Tool ID** and **Version ID** empty to use them. **Use the plain form**
    goes back to the form without a schema, as the [Krini user
    guide](krini.md#submit-a-run) describes it.

## 5. Fill in the inputs and start the run

1. **Aligned reads (BAM):** enter the example that the form proposes, the
   public test file

    ```text
    https://raw.githubusercontent.com/nf-core/test-datasets/3e548a3b34994380db1602506e0721fadbad6de1/data/genomics/sarscov2/illumina/bam/test.paired_end.bam
    ```

2. **Minimum mapping quality:** set the slider to `20`.
3. **Read filter:** choose `proper_pairs`.
4. Select **Submit Run**.

Krini checks your values as you type, against the schema and against what
Conquest supports: a value outside 0 to 60, or a file URL with a scheme
that the schema or Conquest don't allow (for example, `ftp`), is shown at
its input, and the run isn't sent. From the values, Krini builds the run
request: the workflow URL and type from the tool registry, and the
parameters with the names that WDL expects (for example,
`io_schema_demo.reads`). You don't see or write that JSON.

**Check:** Krini shows the run ID. Note it.

Krini also writes where the schema came from into the tags of the run:
`io_schema.source` (here `trs`), `io_schema.trs_url`, `io_schema.tool_id`,
`io_schema.version_id` and `io_schema.descriptor_type`. With them, it
finds the schema again when you open the run (step 8).

## 6. Follow the run and its log

1. Open **Workflows** again. Your run is in the list with its state (see
   [Follow your workflow runs](krini.md#follow-your-workflow-runs)).
2. Select **View Details** for your run.
3. Open the tab **Run Log**. It shows the log of the workflow engine
   (its standard output and error), which you can read while the run is
   running: Conquest saves the log so far every 30 seconds, and Krini
   loads the run again every 15 seconds until it has ended. **Refresh**
   above the run loads it again at once.
4. Wait until the state of the run is `COMPLETE`.

**Result:** the log grows while the run runs, about half a minute behind
the engine. Until Conquest has saved the log for the first time, the tab
shows "Log not available yet". A long log shows only its last 64 KiB,
with a first line that says so and gives the size of the whole log.

## 7. Read the logs and provenance of the jobs

Conquest runs each step of the workflow as a job, and sends the jobs
through the TES gateway proTES to TES services at the Nodes.

1. Open the tab **Task Logs**. Krini lists the jobs of the run, page by
   page, each with its name, ID, start and end time, exit code and the
   address of the job at the TES service.
2. Open a job. Its logs show the standard output and standard error of
   the job, which Conquest saves from the TES service when the job ends.
   What they hold depends on the TES service: TESK, for example, reports
   both streams together as standard output and leaves standard error
   empty. Long logs show their end, as the run log does.
3. Read the system logs of the job. They say where the job ran: its state
   at the TES service, the service (`endpoint`) and the ID of the job
   there (`remote task`), and a line `provenance:` with the address of
   the job's provenance record.
4. Next to the provenance record, select **View** to read it in Krini, or
   **Download** to save it as a JSON file.

**Result:** the provenance record is proTES' record of the job: to which
TES service it routed the job, and its attempts there. The owner of the
job at proTES is Conquest, which sent the job for you, so proTES doesn't
show you the record itself. When a job ends, Conquest fetches the record
and saves a copy with the outputs of your run, where only you can read it.
At proTES, only a job's owner can read its record, administrators
included (since proTES 0.9.0,
[proTES#568](https://github.com/elixir-cloud-aai/proTES/issues/568)).

A job's logs and its provenance record appear a few seconds after the job
has ended; until then, a log that isn't there yet shows as "Log not
available yet". A job whose TES service reports no output has no logs.
If Conquest couldn't save the logs or the record, the system logs say why
(`executor logs not stored: <reason>` or `provenance not attached:
<reason>`).

## 8. Read the outputs

Open the tab **Outputs** of the run.

**Result:** Krini shows the three outputs of the schema in its order, each
with its title and description: **Filtered reads (BAM)**, **Index of the
filtered reads (BAI)** and **Alignment report (HTML)**. Conquest reports
each as an `https` address of its own, of the form
`<WES API>/runs/<run ID>/files/<key>`, where `<WES API>` is the address
in Conquest's [registry entry][registry-conquest].
Before the run has ended, the tab says that the outputs are shown once it
has; for a run that ended without completing, Krini marks the outputs that
are there as partial, and names those that are missing.

Conquest serves the files of a run only to the run's owner, with the
owner's token. To download an output, use the download that Krini offers
next to it: Krini asks Conquest, with your token, for a download link of
the file in Conquest's object storage, valid for 5 minutes, and your
browser downloads the file from there. Opening the address directly in
your browser doesn't work, because the browser doesn't send your token
(`401 Unauthorized`).

The schema asks for an HTML viewer for the report, so Krini previews
**Alignment report (HTML)** in the tab: it reads the file from Conquest
with your token and shows it in a sandboxed frame, in which none of the
report's scripts run. Conquest sends files for previews (and logs) only up
to 2 MiB; for a larger file, Krini says that it is too large to preview,
and you download it instead.

A preview shows only what the report itself contains: images, styles,
fonts and frames from other web sites are blocked, so your browser loads
nothing from them (but see the note below on address lookups and
connections). This needs the Krini development build
from [krini#161](https://github.com/elixir-cloud-aai/krini/pull/161)
(8 December 2026) on. Earlier builds, including the one that the portal
runs on 8 December 2026 (see [the Krini user guide](krini.md)), still load
a report's images from other web sites.

!!! note "Previews can still look up other web sites' addresses"
    A report can still make your browser look up the address of another
    web site, or open a connection to it, through `preconnect` and
    `dns-prefetch` links, without loading anything from it, until
    [cloud-components#630](https://github.com/elixir-cloud-aai/cloud-components/issues/630)
    is fixed. Preview reports only from workflows that you trust; download
    the others and open them without network access.

Conquest gives the logs, outputs and provenance records of a run only to
the run's owner; it has no view of other people's runs for
administrators.

To download an output from the command line instead (Bash and `curl`),
ask Conquest with your token for the download link, then download the file
from that link without your token. Use the address that Krini shows, and paste your access token from
[Copy your access token](krini.md#copy-your-access-token) when `read` waits
for it:

```bash
ADDRESS='the address that Krini shows'
read -rs TOKEN  # paste the token, then press Enter
# The token goes into a file that only you can read, not into the
# arguments of curl, which other users of the computer could see
( umask 077; printf 'Authorization: Bearer %s\n' "$TOKEN" > auth-header.txt )
LINK=$(curl -fsS -H @auth-header.txt -o /dev/null -w '%{redirect_url}' "$ADDRESS")
rm auth-header.txt
curl -fsS -o report.html "$LINK"
```

The link is valid for 5 minutes. `curl -f` stops with an error, and saves
nothing, if Conquest refuses your token (`401` or `403`) or the link has
expired; copy a new token, or ask for a new link.

Runs from an uploaded schema can't find their schema again; their outputs
show as Conquest reports them, and the page says why. So do runs whose
schema can't be loaded, and runs from the plain form.

## 9. Clean up

- Log out of Krini (see [Log in](krini.md#log-in)).

The run data at Conquest is deleted automatically after a while.

## Where to go next

- Write an I/O Schema for your own workflow: the [I/O Schema
  documentation][io-schema-docs]. Publish the workflow and its schema in a
  tool registry, with the schema as `ga4gh-io.schema.json` of type `OTHER`
  (or a file of type `IO_SCHEMA`) next to the workflow.
- The plain workflow form, and all fields: the [Krini user guide](krini.md).
- The same run from your terminal: [Tutorial: End to End Across
  Nodes](tutorial-end-to-end.md).

## How this tutorial was tested

The tool and its schema were read from the tool registry of ELIXIR On-Cloud
on 6 December 2026, and again with the commands of step 2, which read its
address from the Cloud Registry, on 25 December 2026. On 7 December 2026, without logging in, the portal
listed the tool registry and loaded the demo tool with its schema through
Krini, and Conquest listed WDL 1.1 and refused its run-files addresses
without a token. The steps that need a login (3 to 8) follow the Krini
changes that bring the forms, the outputs and the run's logs, previews and
provenance
([krini#155](https://github.com/elixir-cloud-aai/krini/pull/155),
[krini#156](https://github.com/elixir-cloud-aai/krini/pull/156) and
[krini#159](https://github.com/elixir-cloud-aai/krini/pull/159), live at
the portal since 7 December 2026), the Conquest changes that serve them
([conquest#22](https://github.com/elixir-cloud-aai/conquest/pull/22),
[conquest#23](https://github.com/elixir-cloud-aai/conquest/pull/23) and
[conquest#24](https://github.com/elixir-cloud-aai/conquest/pull/24)), and
the components of [Cloud Components][cloud-components-repo] that Krini
uses; Krini's end-to-end tests run the same flow against mock services.
They have not yet been run end to end at the portal with a member account.
If you follow this tutorial, please tell us what didn't work: in the
[Discussions][elixir-on-cloud-forum] or in an issue in the [docs
repository](https://github.com/elixir-cloud-aai/docs/issues).

[cloud-components-repo]: <https://github.com/elixir-cloud-aai/cloud-components>
[registry-conquest]: <https://registry.elixir-on.cloud/dashboard/services/view/SUAP0W>
[registry-trs-filer]: <https://registry.elixir-on.cloud/dashboard/services/view/EJW598>
[io-schema-docs]: <https://ga4gh-io-schema.readthedocs.io/en/latest/>
[io-schema-repo]: <https://github.com/elixir-cloud-aai/ga4gh-io-schema>
[krini-repo]: <https://github.com/elixir-cloud-aai/krini>
