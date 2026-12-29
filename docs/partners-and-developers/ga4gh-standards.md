# GA4GH Standards

ELIXIR On-Cloud is a [Driver Project][ga4gh-dps] of the [GA4GH][ga4gh]. Its
services implement the APIs of the [GA4GH Cloud Workstream][ga4gh-cloud-ws].
This page lists them, the versions that the stack implements and the workflow
engines that can use them. The specifications define what each API does: read
them, not this page, for the details.

## APIs and versions

The table lists, for each product, the version of the specification that it
implements and the current release of the specification. For the services
that run in the deployment, the [Cloud Registry][elixir-cloud-registry] is
the source of truth: each entry has the version of the API that the service
reports in its service info (see [Find the
services](apis.md#1-find-the-services)). Each version links
to its source: the API specification (or the commit of the specification)
that the product's default branch builds on, and the release page of the
specification. Checked in November 2026.

| Product | API | Implemented version | Current version | Docs |
| --- | --- | --- | --- | --- |
| [proTES](https://github.com/elixir-cloud-aai/proTES) | [TES][ga4gh-tes], for tasks | [1.1.0](https://github.com/elixir-cloud-aai/proTES/blob/dev/pro_tes/api/20221114.117cd92.task_execution_service.openapi.yaml) | [1.1.0](https://github.com/ga4gh/task-execution-schemas/releases/tag/v1.1) | [proTES](https://protes.readthedocs.io/en/latest/) |
| [TESK][tesk] | [TES][ga4gh-tes], for tasks | [1.1.0](https://github.com/elixir-cloud-aai/tesk-api/releases/tag/v2.1.1) (tesk-api 2.1.1) | [1.1.0](https://github.com/ga4gh/task-execution-schemas/releases/tag/v1.1) | [TESK](https://tesk.readthedocs.io/en/latest/) |
| [Funnel][funnel] | [TES][ga4gh-tes], for tasks | not stated: [a commit after 1.1.0](https://github.com/ga4gh/task-execution-schemas/blob/28a83a622e7d84fd4b8d438a6b2e99b0db2e5d5b/openapi/task_execution_service.openapi.yaml) | [1.1.0](https://github.com/ga4gh/task-execution-schemas/releases/tag/v1.1) | [Funnel][funnel] |
| [Poiesis](https://github.com/JaeAeich/poiesis) | [TES][ga4gh-tes], for tasks | not stated: [a commit after 1.1.0](https://github.com/JaeAeich/poiesis/blob/dev/poiesis/api/tes/spec/c4c17c9.openapi.yaml) | [1.1.0](https://github.com/ga4gh/task-execution-schemas/releases/tag/v1.1) | [Poiesis](../operators/services/poiesis.md) |
| [proWES](https://github.com/elixir-cloud-aai/proWES) | [WES][ga4gh-wes], for workflows | [1.1.0](https://github.com/elixir-cloud-aai/proWES/blob/v0.20.0/pro_wes/api/20230914.tag_1_1_0.workflow_execution_service.openapi.yaml) (proWES 0.20.0) | [1.1.0](https://github.com/ga4gh/workflow-execution-service-schemas/releases/tag/1.1.0) | [proWES](https://prowes.readthedocs.io/en/latest/) |
| [Conquest](https://github.com/anuragxxd/conquest) | [WES][ga4gh-wes], for workflows | [1.1](https://github.com/anuragxxd/conquest/blob/master/README.md) (README; no specification file) | [1.1.0](https://github.com/ga4gh/workflow-execution-service-schemas/releases/tag/1.1.0) | see the README |
| [WESkit](https://gitlab.com/one-touch-pipeline/weskit/api) | [WES][ga4gh-wes], for workflows | [1.1.0](https://gitlab.com/one-touch-pipeline/weskit/api/-/blob/master/weskit/api/workflow_execution_service_1.1.0.yaml) | [1.1.0](https://github.com/ga4gh/workflow-execution-service-schemas/releases/tag/1.1.0) | [WESkit](https://gitlab.com/one-touch-pipeline/weskit/documentation) |
| [DRS-Filer](https://github.com/elixir-cloud-aai/drs-filer) | [DRS][ga4gh-drs], for data | [1.5.0](https://github.com/elixir-cloud-aai/drs-filer/blob/dev/drs_filer/api/20250324.fe25c39.openapi.yaml) (default branch, no release yet) | [1.5.0](https://github.com/ga4gh/data-repository-service-schemas/releases/tag/drs-1.5.0) | [DRS-Filer](https://drs-filer.readthedocs.io/en/latest/) |
| [TRS-Filer](https://github.com/elixir-cloud-aai/trs-filer) | [TRS][ga4gh-trs], for tools and workflows | [2.0.2](https://github.com/elixir-cloud-aai/trs-filer/blob/dev/trs_filer/api/20250902.4854e2f.openapi.yaml) | [2.0.2](https://github.com/ga4gh/tool-registry-service-schemas/releases/tag/2.0.2) | [TRS-Filer](https://trs-filer.readthedocs.io/en/latest/) |
| [Cloud Registry](https://github.com/elixir-cloud-aai/cloud-registry) | [Service Registry][ga4gh-service-registry], for finding services | [1.0.0](https://github.com/elixir-cloud-aai/cloud-registry/blob/dev/cloud_registry/api/20201108.e0358db.openapi.yaml) | [1.0.0](https://github.com/ga4gh-discovery/ga4gh-service-registry/releases/tag/1.0.0) | [Cloud Registry](https://cloud-registry.readthedocs.io/en/latest/) |

Notes on the table:

- **TRS-Filer:** the specification file of the TRS release 2.0.2 (commit
  `4854e2f`) states the version `2.1.0`, which the [release
  notes](https://github.com/ga4gh/tool-registry-service-schemas/releases/tag/2.0.2)
  call incorrect: the release is 2.0.2, and there is no release 2.1.0 (see
  [ga4gh/tool-registry-service-schemas#295](https://github.com/ga4gh/tool-registry-service-schemas/issues/295)).
  The table lists `2.0.2`, the version that TRS-Filer reports in its service
  info.
- **Funnel and Poiesis:** neither states a TES release. Both build on a
  commit of the TES repository after the release 1.1.0 (Funnel, now in the
  `calypr` organisation: `28a83a6`, as a Git submodule; Poiesis: `c4c17c9`),
  whose specification file states `1.1.0`.
- **TESK:** the TES API is implemented by
  [tesk-api](https://github.com/elixir-cloud-aai/tesk-api). Since its release
  2.0.0, it accepts the task fields of TES 1.1 and its service info reports
  TES `1.1.0`; earlier releases implement TES 1.0.0.
- **proWES:** implements WES 1.1.0 since its release 0.20.0; earlier
  versions implement WES 1.0.1.
- **DRS-Filer:** is being revived since 2026-11-16, after it had been
  archived. Its default branch implements the current version of the
  specification, and it has a docs site, but no release yet.
- **Conquest:** its README states WES 1.1 (and TES 1.1 for its internal
  task backend); the repository has no specification file.

Check the product's docs for the current state. Some products deviate from
the specification in details: the docs of the product list the deviations
(for example, see the [Cloud Registry
API](https://cloud-registry.readthedocs.io/en/latest/api/#deviations-from-the-ga4gh-specification)).

!!! note "Do your clients support a newer version?"
    Several products implement an older version than the current one. Send
    requests that the version in the table accepts, and read the service
    info of a service (`GET /service-info`) to see what it reports.

## Run workflows through TES

Workflow engines can send their tasks to a TES service instead of running
them on the local machine. This helps if a workflow has steps that need a
GPU or many cores, or if the data must stay at the site where it is stored.

1. Choose a TES service: see [Using the APIs](apis.md).
2. Get an access token: see [Using the APIs](apis.md#2-get-an-access-token).
3. Configure your workflow engine to use the TES service and the token.

The engines below support TES. Each one's docs describe the configuration.

- **Snakemake** uses the [TES executor
  plugin](https://github.com/snakemake/snakemake-executor-plugin-tes). A
  [demo workflow][elixir-cloud-demo-smk] for Snakemake 7, which had TES
  support built in, is available: see [Run Workflows Across
  Nodes](../researchers/federated-workflows.md).
- **Nextflow** uses the [`nf-ga4gh`
  plugin](https://github.com/nextflow-io/nf-ga4gh). Set `plugins { id
  'nf-ga4gh' }` and `process.executor = 'tes'` in `nextflow.config`.
- **cwl-tes** runs CWL workflows with a TES backend: see [cwl-tes][cwl-tes].

For the researcher's view, see [Researchers](../researchers/index.md).
