---
last_verified: 2026-12-14
---

# TES Gateway for ELIXIR-STEERS

This page shows the TES gateway of ELIXIR On-Cloud as delivered for Task 3.4
of [ELIXIR-STEERS][cordis-steers], "Integrating optimisation criteria for
environmental impact in commonly used workflow management systems". It is
for the reviewers and partners of ELIXIR-STEERS, and for anyone who wants to
see what the gateway does today: what was committed, what runs, the
evidence, and what is planned. The facts of the deployment, such as its
configuration, are on the [proTES](../operators/services/protes.md) page,
which this page links to instead of repeating them.

![Funded by the European Union](../images/eu_funded_en_pos.png){ .only-light width="300" }
![Funded by the European Union](../images/eu_funded_en_neg.png){ .only-dark width="300" }

ELIXIR-STEERS has received funding from the European Union's Horizon Europe
research and innovation programme under grant agreement No 101131096. See
[Funding](#funding).

## Commitment and delivery

As of December 2026, unless a row gives a later date, with the commitments
of Task 3.4 as its tracking issue ([generic-issues#216][gi-216]) quotes
them:

| Commitment | Delivered | Evidence |
|---|---|---|
| "Set up a centralised ELIXIR GA4GH TES gateway" | [proTES](https://github.com/elixir-cloud-aai/proTES) 0.12.0 runs at `https://gateway-tes.elixir-on.cloud/ga4gh/tes/v1` (as of 2 January 2027), in front of six TES services: the TESK and the Poiesis of the FI Node, the TESK and the Poiesis of the CZ Node, the TESK of the DE Node and the TESK that JAN DIGITRUST operates. Only members of the LS Login group `ECP_CLN:EOC-Compute` may run jobs, and only the owner of a job can see it | The gateway's public [service info][protes-service-info], which lists its version and its TES services; the [v0.12.0 release][protes-0.12.0]; [proTES](../operators/services/protes.md#in-the-elixir-on-cloud) |
| | Jobs (TES tasks) ran through the gateway at every TES service of the FI and CZ Nodes, pinned and unpinned, with LS Login tokens; members were allowed, others refused | The end-to-end walk of 2026-12-02 ([generic-issues#44][gi-44]); [Tutorial: End to End Across Nodes](../researchers/tutorial-end-to-end.md) |
| | A federated learning job ran from the Krini portal through the gateway at four sites, the TESK and the Poiesis of the FI and CZ Nodes, one job per site | The four-site run of 2026-12-02 ([generic-issues#193][gi-193]); [NVFlare Testbed](nvflare-wes-testbed.md) |
| | Jobs ran through the gateway at all six TES services, and both routing choices, by carbon intensity and by data locality, were compared with the default routing | The two comparisons of 2027-01-01 ([Routing results](#routing-results)) |
| "Help improve TES support in Nextflow" | Nextflow (and WDL and Snakemake) workflows run on Conquest, a GA4GH WES at the CZ Node, which sends every task of a workflow through the gateway | A Nextflow run through Conquest and the gateway in the walk of 2026-12-02 ([generic-issues#44][gi-44]); Conquest's public [service info][conquest-service-info] |
| | Four fixes by ELIXIR On-Cloud to the TES support of nf-ga4gh, Nextflow's GA4GH plugin, are released: task metrics and `env` outputs are no longer lost, output patterns with alternatives work, optional outputs may be missing, and jobs can create their output directories. More is planned (see [Planned](#planned)) | [nf-ga4gh 1.6.1][nf-ga4gh-1.6.1] (pull requests [38][nf-ga4gh-38] and [42][nf-ga4gh-42]) and [1.7.0][nf-ga4gh-1.7.0] (pull requests [78][nf-ga4gh-78] and [89][nf-ga4gh-89]) |

## Architecture

```mermaid
flowchart LR
    users["Clients: Krini portal,<br/>GA4GH SDK command line, curl"]
    conquest["Conquest (GA4GH WES)<br/>CZ Node"]
    protes["proTES (TES gateway)<br/>central service"]
    tesk_fi["TESK, FI Node"]
    poiesis_fi["Poiesis, FI Node"]
    tesk_cz["TESK, CZ Node"]
    poiesis_cz["Poiesis, CZ Node"]
    tesk_de["TESK, DE Node"]
    tesk_jd["TESK, JAN DIGITRUST"]
    users -- "workflows" --> conquest
    users -- "jobs" --> protes
    conquest -- "jobs of workflows" --> protes
    protes --> tesk_fi
    protes --> poiesis_fi
    protes --> tesk_cz
    protes --> poiesis_cz
    protes --> tesk_de
    protes --> tesk_jd
```

Clients send jobs to the gateway with the user's LS Login token, or
workflows to Conquest, which checks the user's token and turns each step
into a job for the gateway. Conquest sends these jobs with a token of its
own LS Login client, which may name the user that it acts for. The gateway
checks the token and sends each job to one of its TES services: in random
order by default, in the order of a routing preset that the client chose, or
only to the services that the client named. Who may do what is in
[Access control for compute](../operators/policies.md#access-control-for-compute)
and [proTES](../operators/services/protes.md#configuration).

## Live features

Each feature below is live on the gateway as of December 2026. The first
five keep jobs from waiting, holding resources or moving data for nothing,
or send them where the electricity is cleaner; the last three make the
compute that jobs use visible, to their owners and, without personal data,
to the infrastructures that ran them. The settings and their values are on the [proTES](../operators/services/protes.md#configuration)
page.

| Feature | What it does for compute use | Status |
|---|---|---|
| Failover on `503` | A TES service that is full can refuse a new job with `503 Service Unavailable`, and the gateway sends the job to the next TES service, instead of leaving it to wait or fail. Applies to the TES services that answer `503` before they create anything, so that no job runs twice | Live since 2026-12-10 (proTES 0.10.0) |
| Cancelling stuck jobs | The gateway cancels a job that its TES service keeps `QUEUED` or `INITIALIZING` for too long, so that it no longer holds resources there, and tells the owner why | Live since 2026-12-10 (proTES 0.10.0) |
| Pinning | A client can send a job to named TES services only (tag `gateway.backends`), for example to the Node that holds its data, so that the data doesn't move | Live |
| Carbon-aware routing | With the job tag `gateway.pipeline` set to `green`, the gateway first tries the TES services with the lowest estimated emissions for the resources that the job asks for. It is a choice per job; jobs without the tag are sent in random order | Live since 2026-12-29 (proTES 0.11.0), for everyone who may run jobs ([generic-issues#229][gi-229]) |
| Routing by data locality | With the job tag `gateway.pipeline` set to `locality`, the gateway first tries the TES services nearest to the job's input data. It is a choice per job, too; if no input can be located, the order is random | Live since 2026-12-29 (proTES 0.11.0), for everyone who may run jobs ([generic-issues#239][gi-239]) |
| Usage records | Every user can get the totals of the resources that their own jobs asked for (`GET /usage`), and the record of each of them (`GET /tasks/{id}/usage`); admins get only anonymous totals over all jobs | Live since 2026-12-08 (proTES 0.9.0); records of single jobs since 2026-12-29 (proTES 0.11.0) |
| Footprint estimates | The usage record of each job holds an estimate of its energy and carbon footprint (CO2e), labelled as an estimate, from the resources that the job asked for; only the owner of the job can read it. It uses one default for the energy overhead of all data centres (PUE 1.52, not the sites' own values) and the carbon intensity of the electricity in the country of the TES service: a live value from [Wattnet][wattnet], or the yearly average of 2025 from [Ember][ember] ([CC BY 4.0][cc-by]) where there is no recent live one. Each record names the source of its value | Live since 2026-12-29 (proTES 0.11.0), for jobs that finish from then on |
| Execution reports | The gateway exports what ran where in the execution report format of ELIXIR Compute, without personal data, to credit the infrastructures that ran the tools (`GET /usage/reports`, for admins) | Live |

The resources in the usage records are those that the jobs asked for, not
measured use. The footprint estimates and the ranking for carbon-aware
routing build on them, so they are estimates, too.

Both routing choices only set the order in which the gateway tries its TES
services: if the first one refuses a job, the next one gets it. How to
choose them is in [Choose Where Your Jobs Run](../researchers/routing.md),
and their limits are in [Routing
presets](../operators/services/protes.md#routing-presets). How they compare
with the random order is in [Routing results](#routing-results). The tag
`gateway.pipeline` is part of an experimental contract between clients and
the gateway, expressed as TES tags, without a change to the TES
specification (see [Tag contract for clients][protes-tag-contract] in the
proTES docs).

### Credits for the data

Live carbon intensity: Data from Wattnet ([wattnet.eu][wattnet]), a service
of the Spanish National Research Council (CSIC), developed within the
GreenDIGIT project (Horizon Europe, grant agreement No. 101131207). Servers
of input data are located with
[IP Geolocation by DB-IP](https://db-ip.com) ([CC BY 4.0][cc-by]).

## Routing results

On 1 January 2027, both routing choices were compared with the default,
random routing on the live gateway (proTES 0.11.0, six TES services), with
the same jobs each time. Each comparison is one short run on one day, with
small jobs: the results show what the routing choices can do, not what they
save for other jobs or at other times.

The results use live carbon intensities from Wattnet and server locations
from DB-IP (see [Credits for the data](#credits-for-the-data)).

### Carbon-aware routing

With `green`, the estimated emissions per job were **about 93% lower** than
the average that random routing would give: 0.0031 g instead of 0.0418 g
CO2e ([generic-issues#230][gi-230]). These are **estimates, not
measurements**. The run sent the same 36 jobs with each routing:

| Routing | Jobs counted | Energy, estimate (kWh) | CO2e, estimate (g) | CO2e per kWh (g) | Mean run time (s) |
|---|---:|---:|---:|---:|---:|
| Default (random) | 35 of 36 | 0.007569 | 1.900 | 251.1 | 41 |
| `green` | 36 of 36 | 0.005088 | 0.111 | 21.8 | 27 |

- **Where the jobs ran:** all 36 `green` jobs ran at the TESK of JAN
  DIGITRUST in France, which a company runs, not an ELIXIR Node. The
  electricity there had the lowest carbon intensity at the time, about 22 g
  CO2e per kWh, against 65 in Finland, 207 in Germany and 367 in the Czech
  Republic. That is the only reason for this choice, not a more efficient
  data centre: the estimates use the same default energy overhead (PUE
  1.52) and power draw for all sites.
- **Two effects:** compared with the default jobs of this run, the `green`
  jobs had 91% less CO2e per kWh, and used an estimated 35% less energy per
  job, because they ran for a shorter time at that site. The second effect
  has nothing to do with carbon.
- **Why 93%, not 94%:** against the default jobs of this run, the
  difference is 94%, but chance sent many of those to Czech sites. The
  average of random routing is the fairer comparison.
- **The cost:** no `green` job ran near its data. 3120 MiB of input data
  moved between sites, against 1980 MiB with the default routing.
- **What the estimates are based on:** the cores and memory that the jobs
  asked for, their run time, and the carbon intensity at the time. They
  leave out moving the data and making the hardware.
- **Not counted:** one default job failed, for a reason unrelated to
  routing.

### Routing by data locality

With `locality`, **all jobs ran at the site of their input data**, and no
input data moved between sites ([generic-issues#243][gi-243]). The run used
six input files, three in Finland and three in the Czech Republic, each
twice, and sent 12 jobs with each routing:

| Routing | Jobs completed | Ran at the site of their input | Input data moved between sites |
|---|---:|---:|---:|
| Default (random) | 11 of 12 | 7 of 12 | 660 MiB |
| `locality` | 12 of 12 | 12 of 12 | 0 |

- **Small set:** how many jobs land near their data by chance varies a lot
  from run to run, so the 660 MiB are no typical value.
- **Single jobs only:** the jobs went straight to the gateway. Workflows on
  Conquest read their inputs from its storage at the CZ Node, so the result
  doesn't hold for them; their comparison is still open
  ([generic-issues#245][gi-245]).
- **One failed job:** one default job failed, for a reason unrelated to
  routing.

### Still running or planned

These runs have no results on this page yet:

- **Benchmark of three workflow engines:** two workflows in Nextflow,
  Snakemake and WDL at all six TES services, 108 runs in total. It started
  on 1 January 2027 ([generic-issues#232][gi-232]).
- **Measured usage:** how the estimates compare with what jobs really use.
  Planned; the gateway doesn't measure usage yet
  ([generic-issues#274][gi-274]).
- **Job cache:** how much computing a cache of results could have saved.
  Planned; nothing is reused ([generic-issues#234][gi-234]).

## Energy label: released, not switched on

proTES 0.12.0, the version that the gateway runs, contains an experimental
plugin that grades jobs like an energy label ([proTES#592][protes-592]). As
of 2 January 2027, it is **not switched on** at the gateway, so no job there
gets a label.

Where an operator switches it on, the usage record of a completed job can
hold two grades, each from A (lowest) to G (highest):

- **Requested energy:** the energy for the resources that the job asked for,
  wherever it ran.
- **CO2e:** the estimated emissions of running the job where it ran.

Each grade compares the job with earlier jobs of the same tool and version
that belong to other owners. Only the owner of the job can see its grades.

The label has limits:

- **Estimates, not measurements:** the grades build on the resources that a
  job asked for, not on those that it used. The grades don't show
  whether a job needed what it asked for, and don't take the size of its
  inputs into account.
- **Enough other jobs needed:** by default, a grade needs at least 20 earlier
  jobs of the same tool and version, from at least 5 other owners. All users
  of a service that submits jobs for them, such as Conquest, count as one
  owner.
- **Not for every job:** jobs whose container image isn't from a source that
  the operator trusts get no label.

The evidence is a local demonstration with made-up users, not a run on the
gateway ([generic-issues#301][gi-301], 30 December 2026). It used proTES
0.11.0 with the same version of the plugin and its default limits, and its
jobs only waited instead of computing. Jobs that asked for more than the
tools need got worse grades for requested energy than the same jobs with
smaller requests. This shows how the label works, not that it saves energy:
the grades depend on what the other users ask for, which was assumed.

How the grades are made, and all limits, are in [Energy
labels][protes-energy-labels] in the proTES docs.

## Planned

As of 2 January 2027, the following is planned. It is work in progress,
not a promise of features or dates; each item links to its issue, where its
state is kept.

- **Measured usage:** what a job really used, next to what it asked for
  ([generic-issues#224][gi-224]). proTES 0.12.0 contains an experimental
  [plugin][protes-measured-usage] for it, which is not switched on at the
  gateway.
- **Keeping outputs where they were computed:** the gateway keeps the
  outputs of a job at the Node that ran it, sends later jobs to their data,
  and lets data leave a Node only from the steps of a workflow that its
  author labels as releasable, with the job tag `data.release`; the label
  is the author's statement, not a permission
  ([generic-issues#235][gi-235]). It depends on how TES services get access
  to storage, which is still being researched (see [Storage](#storage)).
- **Job cache:** reuse the results of a job that the same owner already ran
  with the same inputs, instead of running it again
  ([foca-plugins#108][fp-108]). proTES 0.12.0 contains an experimental
  [plugin][protes-repeated-tasks] that only counts such jobs and reuses
  nothing; it is not switched on at the gateway.
- **Nextflow:** further work on the TES support of Nextflow's GA4GH plugin
  ([generic-issues#219][gi-219]), and Nextflow workflows end to end on the
  federated TES services ([generic-issues#218][gi-218]).

### Storage

Neither the gateway nor the TES services behind it hold keys for storage.
Workflows that write outputs run through Conquest, which gives each run a
bucket of its own. How TES services could get access to storage safely is
being researched ([generic-issues#247][gi-247]) before anything is built.

## Funding

Funded by the European Union. Views and opinions expressed are however those
of the author(s) only and do not necessarily reflect those of the European
Union or the granting authority. Neither the European Union nor the granting
authority can be held responsible for them.

The work on this page is part of [ELIXIR-STEERS][cordis-steers], which has
received funding from the European Union's Horizon Europe research and
innovation programme under grant agreement No 101131096. ELIXIR On-Cloud is
also funded by the [ELIXIR Compute
Platform](https://elixir-europe.org/platforms/compute) (see
[About](../about.md)).

## What's next

- [proTES](../operators/services/protes.md): the deployment's facts and
  configuration.
- [Tutorial: End to End Across Nodes](../researchers/tutorial-end-to-end.md):
  run jobs and workflows through the gateway yourself, with compute access.
- Questions: the [Discussions][elixir-on-cloud-forum] or
  [cloud-service@elixir-europe.org][elixir-on-cloud-email].

[cc-by]: <https://creativecommons.org/licenses/by/4.0/>
[cordis-steers]: <https://cordis.europa.eu/project/id/101131096>
[conquest-service-info]: <https://conquest.dyn.cloud.e-infra.cz/ga4gh/wes/v1/service-info>
[ember]: <https://ember-energy.org/data/yearly-electricity-data/>
[fp-108]: <https://github.com/elixir-cloud-aai/foca-plugins/issues/108>
[gi-44]: <https://github.com/elixir-cloud-aai/generic-issues/issues/44>
[gi-193]: <https://github.com/elixir-cloud-aai/generic-issues/issues/193>
[gi-216]: <https://github.com/elixir-cloud-aai/generic-issues/issues/216>
[gi-218]: <https://github.com/elixir-cloud-aai/generic-issues/issues/218>
[gi-219]: <https://github.com/elixir-cloud-aai/generic-issues/issues/219>
[gi-224]: <https://github.com/elixir-cloud-aai/generic-issues/issues/224>
[gi-229]: <https://github.com/elixir-cloud-aai/generic-issues/issues/229>
[gi-230]: <https://github.com/elixir-cloud-aai/generic-issues/issues/230>
[gi-232]: <https://github.com/elixir-cloud-aai/generic-issues/issues/232>
[gi-234]: <https://github.com/elixir-cloud-aai/generic-issues/issues/234>
[gi-235]: <https://github.com/elixir-cloud-aai/generic-issues/issues/235>
[gi-239]: <https://github.com/elixir-cloud-aai/generic-issues/issues/239>
[gi-243]: <https://github.com/elixir-cloud-aai/generic-issues/issues/243>
[gi-245]: <https://github.com/elixir-cloud-aai/generic-issues/issues/245>
[gi-247]: <https://github.com/elixir-cloud-aai/generic-issues/issues/247>
[gi-274]: <https://github.com/elixir-cloud-aai/generic-issues/issues/274>
[gi-301]: <https://github.com/elixir-cloud-aai/generic-issues/issues/301>
[nf-ga4gh-1.6.1]: <https://github.com/nextflow-io/nf-ga4gh/releases/tag/1.6.1>
[nf-ga4gh-1.7.0]: <https://github.com/nextflow-io/nf-ga4gh/releases/tag/1.7.0>
[nf-ga4gh-38]: <https://github.com/nextflow-io/nf-ga4gh/pull/38>
[nf-ga4gh-42]: <https://github.com/nextflow-io/nf-ga4gh/pull/42>
[nf-ga4gh-78]: <https://github.com/nextflow-io/nf-ga4gh/pull/78>
[nf-ga4gh-89]: <https://github.com/nextflow-io/nf-ga4gh/pull/89>
[protes-0.12.0]: <https://github.com/elixir-cloud-aai/proTES/releases/tag/v0.12.0>
[protes-592]: <https://github.com/elixir-cloud-aai/proTES/issues/592>
[protes-tag-contract]: <https://protes.readthedocs.io/en/v0.12.0/plugins/#tag-contract-for-clients>
[protes-energy-labels]: <https://protes.readthedocs.io/en/v0.12.0/plugins/#energy-labels-opt-in>
[protes-measured-usage]: <https://protes.readthedocs.io/en/v0.12.0/plugins/#measured-usage-opt-in>
[protes-repeated-tasks]: <https://protes.readthedocs.io/en/v0.12.0/plugins/#counting-repeated-tasks-opt-in>
[protes-service-info]: <https://gateway-tes.elixir-on.cloud/ga4gh/tes/v1/service-info>
[wattnet]: <https://wattnet.eu>
