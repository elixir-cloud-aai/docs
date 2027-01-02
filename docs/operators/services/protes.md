---
last_verified: 2026-12-12
---

# proTES

[proTES](https://github.com/elixir-cloud-aai/proTES) is a gateway for
[GA4GH TES][ga4gh-tes] services. It receives task requests, applies
middleware (plugins) and forwards each task to one of the TES services that
it knows.

## Role in the deployment

proTES sits in front of the Nodes' TES services: clients send their tasks
to proTES, and proTES distributes them to the Nodes. It can read
the verified TES services of a [Cloud Registry][elixir-cloud-registry], so
that a new Node is used once it is registered and verified; the ELIXIR
On-Cloud's proTES lists its TES services in its configuration instead
(see below). Register a proTES that you deploy in the Cloud Registry like
any other TES service, and end every upgrade or change of it by updating
its entry, or checking that sync did (see [After a deployment or an
upgrade](../using-cloud-registry.md#after-a-deployment-or-an-upgrade)).

## Docs

- [proTES docs](https://protes.readthedocs.io/)
- [Deployment (Helm chart)](https://protes.readthedocs.io/en/latest/deployment/)
- [Configuration, including the discovery of TES services in a Cloud
  Registry](https://protes.readthedocs.io/en/latest/configuration/)
- [Plugins](https://protes.readthedocs.io/en/latest/plugins/)

## Offer routing presets

By default, proTES tries its TES services in random order. You can offer your
users other orders, as presets that they choose by name with the tag
`gateway.pipeline`. This section is for operators of a proTES of their own, and
describes version 0.12.0; what the ELIXIR On-Cloud offers is in [Routing
presets](#routing-presets). For the preset `locality`, which prefers the TES
services nearest to the input data:

1. **Get a GeoIP database.** proTES needs it to locate the servers of inputs
   without asking an online service. The image doesn't contain one. Download
   one in MaxMind DB format, for example, DB-IP's free [IP to City
   Lite](https://db-ip.com/db/download/ip-to-city-lite), whose license asks
   you to credit DB-IP. Mount it into the app's pods (see [Volumes of your
   own][protes-volumes]). proTES doesn't start without the file. Replace it
   every few months, as addresses move.
2. **Set the coordinates of each TES service** in the Helm values.
   Without them, proTES looks up the address of the TES service in the
   database, which is less exact:

    ```yaml
    tes:
      backends:
        - type: ga4gh-tes
          url: https://tes.example.org
          location: {latitude: <LATITUDE>, longitude: <LONGITUDE>}
    ```

3. **Define the preset**, and let clients choose presets only, not send
   pipelines of their own. The random order stays the default, and the
   fallback for jobs whose inputs can't be located:

    ```yaml
    plugins:
      available:
        tes.routing.distance:
          distribution: foca-plugin-tes-routing-distance
          config:
            provider: offline
            database: <PATH_OF_THE_DATABASE>
      presets:
        locality:
          - id: route
            alternatives:
              - plugin: tes.routing.distance
              - plugin: generic.routing.random
      clientPipelines:
        enabled: true
        allowed: [presets]
    ```

4. **Decide who may choose it.** With the values above, everyone who may
   create tasks can. To limit the preset, list `roles` under
   `tes.routing.distance` (see [Presets for roles][protes-presets]).
   If a workflow service names the users that it acts for, both the service
   and the user need the role, and proTES doesn't know roles that users have
   only through their groups. It then refuses the preset for them (see
   [Choices forwarded for users][protes-forwarded-choices]).
5. **Let workflow services pass the choice on.** In [Conquest][conquest-run-tags]
   (the fork of ELIXIR On-Cloud), list the tag in the settings of the endpoint
   that is your gateway. Without this setting, Conquest passes on no tags of
   a run:

    ```yaml
    federation:
      config:
        endpoints:
          - name: gateway
            url: https://<HOST>/ga4gh/tes/v1
            forward_run_tags: ["gateway.pipeline"]
    ```

    Name single tags rather than a pattern such as `gateway.*`, which would
    also let users choose TES services with `gateway.backends`. If Conquest
    copies the inputs of runs to its own storage, `locality` prefers the TES
    services near that storage, not near the original data.

**Check:** with a user's token, `GET /ga4gh/tes/v1/plugins` lists the preset,
and a task with the tag `gateway.pipeline` set to `locality` gets the tag
`gateway.pipeline_source` with the value `preset:locality`.

The plugin can also measure the sizes of inputs (`measure_input_bytes`, off by
default). proTES then sends requests to addresses that users choose: read the
warning in the [plugin's README][distance-plugin] before you switch it on.

A preset like `green` uses the plugin `tes.routing.carbon`, which needs the
carbon intensity of the electricity at each TES service (see [Energy and
emissions][protes-energy] in the proTES docs).

Tell your users which presets there are, for example, with a page like [Choose
Where Your Jobs Run](../../researchers/routing.md).

## In the ELIXIR On-Cloud

As of December 2026:

| What | Value |
|---|---|
| Registry entry | [ELIXIR On-Cloud TES Gateway][registry-protes] in the Cloud Registry, with the address of its TES API, its version and its environment (`GET /services/ZNJ5SN` in the registry's API) |
| Upgrades | since 2 December 2026, Pubgrade rolls out the patch releases of the running minor version automatically; minor and major versions are upgraded with Helm (see [Configuration](#configuration) for the deployment history) |
| Access | LS Login access tokens of members of the group `ECP_CLN:EOC-Compute`, issued to a client that it accepts, such as Krini's (see [Researchers](../../researchers/index.md#before-you-start)). Members of `ECP_CLN:ADMIN` can't create tasks: admins who run tasks join `ECP_CLN:EOC-Compute` (see the role `admin` below) |
| LS Login client | client ID `7c0c1fc0-e8ca-47d6-a9b2-bdc843961146`, issuer `https://login.aai.lifescience-ri.eu/oidc/`: a TES service behind proTES lists this client ID and accepts it as audience (see [Access control for compute](../policies.md#access-control-for-compute)) |
| TES services | listed in its configuration and in the `backends` of its service info: the TESK of the FI Node, at CSC ([registry entry][registry-tesk-fi]), and the TESK of the CZ Node, at CERIT-SC ([registry entry][registry-tesk-cz]), which proTES calls with an LS Login token of its own client since 26 November 2026 ([generic-issues#111][gi-111]); since 29 November 2026, also the Poiesis of the FI Node ([registry entry][registry-poiesis-fi]) and of the CZ Node ([registry entry][registry-poiesis-cz]), which proTES calls with an API key ([generic-issues#163][gi-163]); since 3 December 2026, also the TESK of the DE Node, at BIH (`https://eoc-tesk.bihealth.org`), which proTES calls with an LS Login token of its own client ([generic-issues#126][gi-126]); since 11 December 2026, also the TESK that JAN DIGITRUST operates ([registry entry][registry-tesk-jd]), which proTES calls with an LS Login token of its own client ([generic-issues#213][gi-213]) |
| Discovery in the Cloud Registry | off |

A Node's TES service is added to the configuration when its admins ask for
it and the service requires LS Login tokens (see [Get added behind the
gateway](../node-onboarding-tutorial.md#7-get-added-behind-the-gateway)).
The service info of proTES (`GET /ga4gh/tes/v1/service-info`) lists the TES
services that it uses.

From proTES 0.8.0, the gateway can pass the identity of the user who
submitted a task to the TES services of the Nodes, as task tags, for
accounting and audit. Since 3 December 2026 (Helm revision 19,
[generic-issues#190][gi-190]), it does so for all its TES services
(`identityTags: true`; for the DE Node's TESK since it was added the same
day, [generic-issues#126][gi-126]), and Conquest's service client may name the user
that it acts for (`on_behalf_of: true`, header `X-On-Behalf-Of`). What it
passes, to whom and why is in [Identity of submitters at the
Nodes](../policies.md#identity-of-submitters-at-the-nodes).

Since 8 December 2026 (proTES 0.9.0), only the owner of a task can read
the task, its provenance and the resources that it used, administrators
included: admins get only anonymous totals over all tasks and the
execution reports (see the roles below).

Since 1 January 2027, the gateway runs proTES 0.12.0. Which of its optional
features are on is in [Configuration](#configuration).

### Configuration

The effective configuration of the ELIXIR On-Cloud's proTES, as of
18 November 2026 for the token issuer, the audience and the groups, and of
1 January 2027 (Helm revision 32) for everything else (see [Access
control in the proTES 0.12.0
docs](https://protes.readthedocs.io/en/v0.12.0/access-control/#roles) for
what the roles may do):

| Setting | Value |
|---|---|
| Deployment | since 1 January 2027 (Helm revision 32): the chart and image of the [v0.12.0 release](https://github.com/elixir-cloud-aai/proTES/releases/tag/v0.12.0) on CSC's Rahti, image `elixircloud/protes:0.12.0@sha256:0ddb1e8979ac3e360fdcb6e0eb05095971c5c908cb3d88d5a55cb7fff1364f0a` (signed by proTES' release workflow), with MongoDB 7.0 and RabbitMQ 4.3 from the chart |
| Earlier versions | the [v0.11.0 release](https://github.com/elixir-cloud-aai/proTES/releases/tag/v0.11.0), image `elixircloud/protes:0.11.0@sha256:1de371d0456b5e1f2b6c5738c0e1447baea9db6d2ab139ef71ee78632cd9c52e` (Helm revisions 28 to 31, from 29 December 2026, [generic-issues#303][gi-303]; revisions 29 to 31 switched on the footprint estimates and the routing presets), the [v0.10.0 release](https://github.com/elixir-cloud-aai/proTES/releases/tag/v0.10.0), image `elixircloud/protes:0.10.0@sha256:d11c19739a4827ae871c2f84e3f6227b23394a69acaa760c223434695f709e18` (Helm revisions 24 to 27, from 10 December 2026; revisions 25 to 27 changed only the TES services), the [v0.9.0 release](https://github.com/elixir-cloud-aai/proTES/releases/tag/v0.9.0) (Helm revision 23, from 8 December 2026), the [v0.8.0 release](https://github.com/elixir-cloud-aai/proTES/releases/tag/v0.8.0) (from Helm revision 18, 1 December 2026), and the chart in `deployment/` of the `dev` commit `8e31da3` with its image (Helm revisions 16 and 17, from 29 November 2026). The upgrades to 0.9.0, 0.10.0, 0.11.0 and 0.12.0 stopped all pods of the earlier version before the new ones started, without a rolling update (see the [upgrade notes](https://protes.readthedocs.io/en/latest/upgrading/)) <!-- historical --> |
| Token issuer | LS Login only: `https://login.aai.lifescience-ri.eu/oidc/` |
| Audience | the LS Login clients of Krini and of the Cloud Registry UI |
| Groups | read from LS Login's userinfo endpoint, claim `eduperson_entitlement` |
| Role `user` | `urn:geant:lifescience-ri.eu:group:elixir:ECP_CLN:EOC-Compute#aai.lifescience-ri.eu`: create tasks, list and read the plugins |
| Role `admin` | `urn:geant:lifescience-ri.eu:group:elixir:ECP_CLN:ADMIN#aai.lifescience-ri.eu`: anonymous totals of the resources that all tasks used (`GET /usage`, withheld if they cover fewer tasks than `custom.accounting.min_aggregate_tasks`, by default 5; since 29 December 2026, proTES 0.11.0, also single sums that would tell what fewer tasks used) and the execution reports (`GET /usage/reports`), none of them with task content. Since 8 December 2026 (proTES 0.9.0), admins get neither the provenance nor the resource usage of single users' tasks: before, they got the usage per user and the provenance of all tasks. Since 25 November 2026, no added rule gives it the rights of `user`: only members of `ECP_CLN:EOC-Compute` may create tasks (see [Access control for compute](../policies.md#access-control-for-compute)), so admins who run tasks join `ECP_CLN:EOC-Compute`. Since 1 December 2026 (proTES 0.8.0), FOCA's permissions API is off: `/admin/access-control/permissions` returns `404`, so nobody can make themselves the owner of another user's task |
| Other tokens | valid tokens without either group get `403 Forbidden` when they create tasks or use plugins, and see only their own tasks (none, unless their user created tasks before leaving `ECP_CLN:EOC-Compute`); the service info is public |
| Own tasks | only the user who created a task can list, read and cancel it and get its provenance (`GET /tasks/{id}/provenance`), also after leaving `ECP_CLN:EOC-Compute`; admins can't, since 8 December 2026 (proTES 0.9.0) not even the provenance. For a task that a service client, such as Conquest, created for a user, the owner is the service client |
| Usage | since 8 December 2026 (proTES 0.9.0), every authenticated caller gets the totals of the resources of their own tasks with `GET /usage`, including the tasks that service clients ran for them, and nobody else's; since 29 December 2026 (proTES 0.11.0), the owner of a finished task also gets the record of that task with `GET /tasks/{id}/usage` (see [Usage](https://protes.readthedocs.io/en/v0.12.0/api/#usage) in the proTES docs) |
| Footprint estimates | on since 29 December 2026, 12:41 UTC (Helm revision 29), for tasks that finish from then on: the usage record of a task holds an estimate of its energy and emissions (CO2e), labelled as an estimate, from the resources that the task requested, not from measured use. Only the owner of the task can read it (`GET /tasks/{id}/usage`); admins get only anonymous sums. The PUE (power usage effectiveness) is 1.52 for all sites: a default, the industry average of the [Uptime Institute's 2026 survey](https://datacenter.uptimeinstitute.com/rs/711-RIA-145/images/UptimeInstitute.GlobalDataCenterSurvey.2026.pdf), not the sites' own values. The carbon intensity of the electricity is that of the country of the TES service: the live value from [Wattnet](https://wattnet.eu) if there is one that is at most 3 hours old when the task finishes, otherwise the yearly average of 2025, in gCO2e/kWh: FI 58.75, CZ 400.83, DE 334.12, FR 41.22 (source: [Ember](https://ember-energy.org/data/yearly-electricity-data/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), rounded). Each record names the value that it used, its source (`carbon_intensity_source`: `wattnet` for a live value, `settings` for a yearly one) and the time that it refers to; tasks that finished on 29 December 2026 before the live values were switched on have yearly ones. See [Credits for the data](#credits-for-the-data) and [Energy and emissions](https://protes.readthedocs.io/en/v0.12.0/configuration/#energy-and-emissions) in the proTES docs |
| TES services | since 26 November 2026: the TESK of the FI Node ([registry entry][registry-tesk-fi]) and the TESK of the CZ Node ([registry entry][registry-tesk-cz]), both with `auth: client_credentials` (a token of proTES' own LS Login client, client ID above); since 29 November 2026: the Poiesis of the FI Node ([registry entry][registry-poiesis-fi]) and of the CZ Node ([registry entry][registry-poiesis-cz]), both with `auth: api_key` (see [API keys for Poiesis](#api-keys-for-poiesis)); since 3 December 2026: the TESK of the DE Node, at BIH, at `https://eoc-tesk.bihealth.org`, with `auth: client_credentials` (BIH runs it with TESK chart 0.4.0 and tesk-api 2.0.0 and lists proTES' client among its token clients, [generic-issues#170][gi-170]); since 11 December 2026 (Helm revision 26): the TESK that JAN DIGITRUST operates ([registry entry][registry-tesk-jd]), with `auth: client_credentials` ([generic-issues#213][gi-213]). All six with `identityTags: true` |
| Failover | since 10 December 2026 (proTES 0.10.0), a TES service that answers a new task with `503 Service Unavailable` has refused it, and proTES sends the task to the next TES service (`refusalStatuses`, by default `[503]`; see [TES instances](https://protes.readthedocs.io/en/v0.12.0/configuration/#tes-instances) in the proTES docs): this holds for the TESKs of the FI and CZ Nodes, which answer `503` before a task exists, and since 13 December 2026 (Helm revision 27) for the TESK of JAN DIGITRUST, a standard TESK deployment that does the same. `refusalStatuses: []`, that is, no failover after a `503`, as the task could then run twice: both Poiesis, whose `503` may come after they created part of the task, and the TESK of the DE Node, until its operators have said what a `503` means there. With the default, if the last TES service tried answers `503`, for example the only one that a task is pinned to, `POST /tasks` fails with `503` and the task isn't kept, so the client may submit it again |
| Stuck tasks | since 10 December 2026 (proTES 0.10.0), proTES cancels a task at its TES service and sets it to `SYSTEM_ERROR`, with a system log that says why, if the TES service keeps it `QUEUED` for more than 6 hours (`max_queued_time: 21600`) or `INITIALIZING` for more than 2 hours (`max_initializing_time: 7200`) in a row; the defaults are 1 hour each. The limit for `QUEUED` is long because TESK reports a task as `QUEUED` again while the pod of a later executor waits for resources. If the cancel doesn't take, proTES retries it for at most 1 hour (`max_cancel_time`, the default). See [Task tracking](https://protes.readthedocs.io/en/v0.12.0/operations/#task-tracking) in the proTES docs |
| Plugins | proTES' default pipeline tries the TES services in random order (`generic.routing.random`). Since 29 December 2026, clients may choose one of two presets instead, `green` (`tes.routing.carbon`) and `locality` (`tes.routing.distance`), with the tag `gateway.pipeline` (see [Routing presets](#routing-presets)), but can't send pipelines of their own (`clientPipelines` on, for presets only). They may also pin a task to TES services with the tag `gateway.backends` (`clientBackends` on). The other plugins that the image has are not enabled: those for data placement and, new in 0.12.0, for energy labels, measured usage and the count of repeated tasks. The service info lists the capabilities `routing-by-carbon-emissions` and `routing-by-data-locality`, `client_backends: true` and `client_pipelines: true` |

LS Login releases only the groups assigned to the client's facility, so a
new client that should reach proTES needs `ECP_CLN:EOC-Compute` (and
`ECP_CLN:ADMIN`, for the role `admin`) assigned to its facility and its
client ID added to the audience (see [LS Login](../ls-login.md)).

The mapping matches the subgroup values, not the parent group `ECP_CLN`:
members of a subgroup carry the parent value only if the parent group is
assigned to the facility of the token's client, too
([generic-issues#46][gi-46]). Members of other `ECP_CLN` subgroups get no
role.

proTES has an LS Login client of its own (client ID above). Since
26 November 2026, it sends a token of that client (OAuth 2.0 client
credentials) to the TESKs of the FI and CZ Nodes, and since
3 December 2026 to the TESK of the DE Node, which all require LS Login
tokens ([generic-issues#111][gi-111], [generic-issues#138][gi-138],
[generic-issues#126][gi-126]).

### Routing presets

Without the tag `gateway.pipeline`, proTES tries its TES services in random
order. Since 29 December 2026, everyone who may create tasks can choose
another order for a task, with one of two presets
([generic-issues#229][gi-229], [generic-issues#239][gi-239]):

| Preset | TES services tried first | How proTES ranks them |
|---|---|---|
| `green` | those with the lowest estimated emissions for the CPU cores and memory that the task requests | By the same method, defaults and sources of the carbon intensity as the footprint estimates (see [Configuration](#configuration)), with the values at the time when the task is created. TES services within 10% of the lowest estimate are tried in random order |
| `locality` | those nearest to the input data of the task | By the distance between the server of each input and the location that is configured for each TES service. proTES looks up the servers' addresses in its own copy of a GeoIP database, not at an online service. TES services at the same distance are tried in random order |

To choose a preset, set the tag in the task, as below. How to do so with the
command line, Nextflow and Conquest is in [Choose Where Your Jobs
Run](../../researchers/routing.md).

```json
{
  "name": "hello-green",
  "tags": {"gateway.pipeline": "green"},
  "executors": [
    {
      "image": "alpine:3.22",
      "command": ["echo", "Hello from ELIXIR On-Cloud"]
    }
  ]
}
```

With an access token, `GET /ga4gh/tes/v1/plugins` lists the presets that you
may choose. proTES refuses a task that names an unknown preset (`400 Bad
Request`). The provenance of a task (`GET
/ga4gh/tes/v1/tasks/<TASK_ID>/provenance`, for its owner only) shows the
preset and the order of the TES services.

What to know before you choose one:

- **They only set the order.** If the first TES service refuses the task,
  the next one gets it, also if its emissions are higher or it is farther
  away. To keep a task at certain TES services, pin it (see [Pinning tasks
  to a TES instance][protes-pinning] in the proTES docs).
- **`green` ranks by estimates.** All TES services have the same default
  PUE and power draw, so only the carbon intensity of their countries tells
  them apart. The ranking ignores data transfers and queues.
- **`locality` needs inputs that it can locate:** URLs with `http`, `https`,
  `ftp`, `ftps` or `sftp` on a public server. A task without any, for
  example, with `s3://` inputs only, gets the random order. A GeoIP database
  locates a server to a city at best.
- **`locality` asks for the sizes of inputs.** proTES sends a `HEAD` request
  to the servers of up to 16 `https` inputs of a task. The usage record then
  holds an estimate of the input data that moved between sites
  (`input_transfer_estimate`), for the owner of the task only.
- **Workflows on Conquest** get a preset with the same tag on the run:
  Conquest is set up to pass it to the tasks of the run
  ([generic-issues#253][gi-253]). These tasks read their inputs from
  Conquest's storage at the CZ Node, so for them `locality` prefers the TES
  services of the CZ Node, wherever the original data are
  ([generic-issues#223][gi-223]).
- **Savings depend on the tasks and the day.** On 1 January 2027, each
  preset was compared once with the random order, with small tasks. With
  `green`, the estimated (not measured) emissions per task were about 93%
  lower than the average of random routing, but more input data moved
  between sites; all its tasks ran at the TESK of JAN DIGITRUST in France,
  which a company runs ([generic-issues#230][gi-230]). With `locality`, all
  tasks ran at the site of their input data
  ([generic-issues#243][gi-243]). The numbers and their limits are in
  [Routing results](../../demos/steers-tes-gateway.md#routing-results).

See [Presets for roles][protes-presets] and [Tag contract for
clients][protes-tag-contract] in the proTES docs; the contract is
experimental, so tag names and values may change.

### Credits for the data

- Live carbon intensity: Data from Wattnet
  ([wattnet.eu](https://wattnet.eu)), a service of the Spanish National
  Research Council (CSIC), developed within the GreenDIGIT project (Horizon
  Europe, grant agreement No. 101131207). See also Wattnet's
  [terms](https://wattnet.eu/terms).
- Yearly carbon intensity:
  [Ember](https://ember-energy.org/data/yearly-electricity-data/), [CC BY
  4.0](https://creativecommons.org/licenses/by/4.0/), rounded.
- Locations of servers: [IP Geolocation by DB-IP](https://db-ip.com), [CC BY
  4.0](https://creativecommons.org/licenses/by/4.0/).

### API keys for Poiesis

Poiesis doesn't accept the tokens of proTES' own LS Login client: it checks
the group `ECP_CLN:EOC-Compute`, which client-credentials tokens don't
carry, and its maintainers declined a mode for service clients
([JaeAeich/poiesis#208][poiesis-208]). It accepts API keys instead (see
[Poiesis](poiesis.md)). So proTES calls each Poiesis with an API key of its
own (`auth: api_key`, see [API keys of TES instances][protes-api-keys] in
the proTES docs), sent as `Authorization: Bearer <key>`:

| What | Value |
|---|---|
| Keys | one per Poiesis, never shared: `protes-gateway-fi-<yyyymmdd>` at the FI Node, `protes-gateway-cz-<yyyymmdd>` at the CZ Node, scopes `tasks:read` and `tasks:write` |
| Owner | the LS Login account of the gateway's maintainer ([uniqueg](https://github.com/uniqueg)), a member of `ECP_CLN:EOC-Compute`, who minted the keys with a Krini token (Poiesis lets only Krini's tokens mint keys). The ELIXIR On-Cloud has no functional LS Login accounts |
| Lifetime | 90 days, the longest Poiesis allows; the current keys, minted on 28 November 2026, expire on 26 February 2027 at 23:31 UTC |
| Storage | the Kubernetes Secrets `protes-poiesis-fi-api-key` and `protes-poiesis-cz-api-key` (data key `api-key`) in the `protes` namespace; the chart passes them to the app and the worker as `TES_POIESIS_FI_API_KEY` and `TES_POIESIS_CZ_API_KEY`. The annotations of each Secret name the key's ID, owner and expiry, never the key |
| Until | proTES exchanges the tokens of its users for tokens of each TES service (OAuth 2.0 token exchange, [proTES#501][protes-501]); then the keys are revoked |

What this means:

- Poiesis sees every task that proTES sends to it as a task of the key's
  owner. Users still see only their own tasks in proTES, but the quotas,
  accounting and access control of Poiesis apply to the owner's account,
  and anyone with access to that account at Poiesis sees all of these
  tasks.
- A key keeps the groups of its owner as of minting until it expires or is
  revoked. If the owner leaves `ECP_CLN:EOC-Compute`, mint new keys with
  another member's account and put them in place (see the rotation below),
  then revoke the old keys. Tasks sent with an old key belong to the old
  owner at Poiesis: the new key can't read or cancel them, so revoke the
  old keys only once those tasks have finished, or accept that proTES
  loses track of them.
- An expired or revoked key gets `401 Unauthorized` at its Poiesis. proTES
  then sends new tasks to the other TES services (a task pinned to that
  Poiesis fails), and can't track or cancel the tasks at that Poiesis until
  it has a valid key.

To rotate a key, at the latest two weeks before it expires:

1. Mint a new key at that Poiesis with a Krini token of the owner, with the
   same scopes and 90 days (see [API keys][poiesis-api-keys] in the Poiesis
   docs).
2. Replace the key in its Secret, keeping the Secret's metadata, and
   update the annotations that name the key's ID and expiry, for example:

    ```sh
    kubectl patch secret protes-poiesis-fi-api-key -n protes \
      --type merge --patch-file <PATCH>
    kubectl annotate secret protes-poiesis-fi-api-key -n protes \
      --overwrite <ANNOTATIONS>
    ```

    where `<PATCH>` is a file that holds `{"stringData": {"api-key":
    "<the new key>"}}` and `<ANNOTATIONS>` the annotations of the new key
    (`<name>=<value>`). Delete the file afterwards.

3. Restart the app and the worker, which read the key at start, and wait
   until both have rolled out, so that no pod uses the old key:

    ```sh
    kubectl rollout restart deploy/protes deploy/protes-worker -n protes
    kubectl rollout status deploy/protes -n protes
    kubectl rollout status deploy/protes-worker -n protes
    ```

4. Send a task pinned to that Poiesis through proTES (see [Pinning tasks to
   a TES instance][protes-pinning] in the proTES docs) and check that it
   completes.
5. Revoke the old key at Poiesis (`DELETE /poiesis/v1/api-keys/<KEY_ID>`
   with the owner's token).

If a key leaks, revoke it at its Poiesis first, then rotate it.

To roll back, that is, to take both Poiesis out of the gateway:

1. Remove the two Poiesis from the TES instances of proTES' configuration
   (see [TES instances][protes-tes-instances] in the proTES docs) and
   upgrade the release, or roll the Helm release back to the revision
   before the Poiesis were added (`helm history` and `helm rollback` in
   the `protes` namespace). The deployment before ran the
   [v0.7.0 release](https://github.com/elixir-cloud-aai/proTES/releases/tag/v0.7.0), <!-- historical -->
   which has no API keys.
2. Check that the service info of proTES lists only the TESKs under
   `backends`.
3. Revoke both keys at their Poiesis once the tasks sent with them have
   finished: proTES no longer tracks them.
4. Update this page and [Poiesis](poiesis.md).

[conquest-run-tags]: <https://github.com/elixir-cloud-aai/conquest/blob/07f9fc3/README.md#federation-remote-tes-endpoints>
[distance-plugin]: <https://github.com/elixir-cloud-aai/foca-plugins/tree/foca-plugin-tes-routing-distance-v0.3.0/plugins/tes/routing/distance#input-bytes-per-location-opt-in>
[gi-138]: <https://github.com/elixir-cloud-aai/generic-issues/issues/138>
[gi-163]: <https://github.com/elixir-cloud-aai/generic-issues/issues/163>
[gi-223]: <https://github.com/elixir-cloud-aai/generic-issues/issues/223>
[gi-229]: <https://github.com/elixir-cloud-aai/generic-issues/issues/229>
[gi-230]: <https://github.com/elixir-cloud-aai/generic-issues/issues/230>
[gi-239]: <https://github.com/elixir-cloud-aai/generic-issues/issues/239>
[gi-243]: <https://github.com/elixir-cloud-aai/generic-issues/issues/243>
[gi-253]: <https://github.com/elixir-cloud-aai/generic-issues/issues/253>
[poiesis-208]: <https://github.com/JaeAeich/poiesis/issues/208>
[poiesis-api-keys]: <https://poiesis.jaeaeich.com/docs/concepts/api-keys.html>
[protes-501]: <https://github.com/elixir-cloud-aai/proTES/issues/501>
[protes-api-keys]: <https://protes.readthedocs.io/en/latest/access-control/#api-keys-of-tes-instances>
[protes-energy]: <https://protes.readthedocs.io/en/v0.12.0/configuration/#energy-and-emissions>
[protes-forwarded-choices]: <https://protes.readthedocs.io/en/v0.12.0/plugins/#choices-forwarded-for-users>
[protes-pinning]: <https://protes.readthedocs.io/en/latest/plugins/#pinning-tasks-to-a-tes-instance>
[protes-presets]: <https://protes.readthedocs.io/en/v0.12.0/plugins/#presets-for-roles>
[protes-tag-contract]: <https://protes.readthedocs.io/en/v0.12.0/plugins/#tag-contract-for-clients>
[protes-tes-instances]: <https://protes.readthedocs.io/en/v0.12.0/configuration/#tes-instances>
[protes-volumes]: <https://protes.readthedocs.io/en/v0.12.0/deployment/#volumes-of-your-own>

[registry-poiesis-cz]: <https://registry.elixir-on.cloud/dashboard/services/view/5OW5HQ>
[registry-poiesis-fi]: <https://registry.elixir-on.cloud/dashboard/services/view/I818QU>
[registry-protes]: <https://registry.elixir-on.cloud/dashboard/services/view/ZNJ5SN>
[registry-tesk-cz]: <https://registry.elixir-on.cloud/dashboard/services/view/21CCTS>
[registry-tesk-fi]: <https://registry.elixir-on.cloud/dashboard/services/view/PQNXO9>
[registry-tesk-jd]: <https://registry.elixir-on.cloud/dashboard/services/view/N27TBG>

[gi-46]: <https://github.com/elixir-cloud-aai/generic-issues/issues/46>
[gi-111]: <https://github.com/elixir-cloud-aai/generic-issues/issues/111>
[gi-126]: <https://github.com/elixir-cloud-aai/generic-issues/issues/126>
[gi-170]: <https://github.com/elixir-cloud-aai/generic-issues/issues/170>
[gi-190]: <https://github.com/elixir-cloud-aai/generic-issues/issues/190>
[gi-213]: <https://github.com/elixir-cloud-aai/generic-issues/issues/213>
[gi-303]: <https://github.com/elixir-cloud-aai/generic-issues/issues/303>
