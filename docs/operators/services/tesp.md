---
last_verified: 2026-12-02
---

# TESP

[TESP API][tesp-api-cesnet] is a [GA4GH TES][ga4gh-tes] service from
CESNET. It hands each task to [Pulsar][pulsar-docs], which runs it as a job
of a batch system, such as Slurm, in an Apptainer container.
[TESP-src][tesp-src] deploys it, with a gateway that checks LS Login
tokens, on a single virtual machine of [SURF Research
Cloud][src-portal] (SRC). This page is for operators who deploy TESP and
connect it to the ELIXIR On-Cloud. It describes TESP-src at commit
[`44d1b5f`][tesp-src-44d1b5f], which deploys TESP API from the fork
[mirelaminkova/tesp-api][tesp-api-fork] at commit `c3a9f23`.

## Role in the deployment

TESP is a TES service for Nodes with a batch system, or with a single
virtual machine; the NL Node, at SURF, runs it on SRC. It can't enforce
all of the [access control for
compute](../policies.md#access-control-for-compute) yet: every user
shares one owner of the tasks (see [Known
limitations](#known-limitations)). So, like [Funnel](funnel.md), it isn't
added behind the [gateway](protes.md) yet; ask the
[admins][elixir-on-cloud-email] before you join with it.

TESP-src serves service info of your Node, so register the service by
importing its service info and keep sync on (see [Register
it](#register-it)). End every upgrade or change of it by checking that sync
updated the entry (see [After a deployment or an
upgrade](../using-cloud-registry.md#after-a-deployment-or-an-upgrade)).

## Docs

- [TESP-src README][tesp-src-readme], at `44d1b5f`: the catalog item, all
  parameters, the gateway, resource limits and troubleshooting.
- [TESP API repository][tesp-api-cesnet] (CESNET), and the
  [fork][tesp-api-fork] that TESP-src deploys, which adds fixes for TES and
  S3.
- [Pulsar docs][pulsar-docs].

## How it works

TESP-src installs everything on one virtual machine:

```text
TES client (Krini in the browser, curl, Nextflow)
   │  HTTPS :443, with an LS Login access token
   ▼
nginx (host)          /tes/ → 127.0.0.1:8080
   ▼
gateway (Docker)      answers service-info and CORS itself; asks the
   │                  validator about each token, then calls tesp-api
   │                  with tesp-api's own Basic credentials
   ├──► validator (Docker): issuer, signature, client, groups (user info)
   ▼
tesp-api (Docker)  ──► MongoDB (Docker, task state)
   ▼
pulsar-proxy (Docker) adds Pulsar's private token
   ▼
Pulsar (host, :8913, only from loopback and Docker bridges)
   ▼
Slurm with DRMAA (controller and worker on the same machine)
   ▼
one Apptainer container per task
```

- **Resources:** a task's `cpu_cores` and `ram_gb` become the Slurm
  options `--cpus-per-task` and `--mem`. A task larger than the machine
  fails at once. Memory is enforced by polling, every 10 seconds; CPUs are
  not confined (see [Resource limits][tesp-src-limits]).
- **Storage:** tasks read and write `s3://` URLs on the S3 server set by the
  parameters `src_s3_*`, and HTTP(S) URLs (see [Using S3][tesp-src-s3]).
- **Network fence:** tasks run as the user `pulsar`, and a firewall chain
  keeps them off the network ports of the machine's own services (MongoDB,
  tesp-api, Pulsar, the gateway) and stops them from serving ports (see
  [Task network fence][tesp-src-fence]). This is a network boundary only:
  tasks run as Pulsar's own user, so they can still reach Pulsar on the
  machine itself (see [Known limitations](#known-limitations)).

## Deploy it on SURF Research Cloud

TESP-src is an SRC component: an Ansible playbook that SRC runs on a new
workspace. Add it to a catalog item of your collaborative organisation, set
its parameters there, and create a workspace from it (see [Using the
catalog item][tesp-src-catalog-item]).

1. Set up the catalog item:
    - **Component:** the repository `https://github.com/mirelaminkova/TESP-src`,
      branch `main`, at `44d1b5f` or later, which adds the task network
      fence. Before `cfcb5f9`, the parameters for tokens and CORS below
      are ignored.
    - **External plugin:** `remote_ansible_version: 9.1.0` (ansible-core
      2.16) and `timeout: 3600`, as SURF's catalog item for the NL Node
      has it.
    - **Access rules:** ports `22`, `80` and `443` only. TESP needs no
      other port; tasks shouldn't get one that is open from outside.
2. Set the component parameters. For a Node of the ELIXIR On-Cloud:

    | Parameter | Value |
    |---|---|
    | `src_tes_oauth_enabled` | `true` |
    | `src_tes_oauth_client_ids` | `5fc66010-a596-48e4-8c09-89a767ef136c`, the LS Login client of [Krini](../../researchers/krini.md) |
    | `src_tes_oauth_entitlements` | `urn:geant:lifescience-ri.eu:group:elixir:ECP_CLN:EOC-Compute#aai.lifescience-ri.eu` (see the note below the table) |
    | `src_tes_cors_origins` | `https://portal.elixir-on.cloud,https://krini.rahtiapp.fi`, the two addresses of Krini |
    | `src_tes_basic_auth_sources` | empty, so that only tokens are accepted |
    | `src_tes_oauth_audiences` | empty: Krini's tokens carry no audience for your service, so a value locks Krini's users out |
    | `src_tes_oauth_exempt_client_ids`, `src_tes_oauth_exempt_audiences` | empty: no service client (see [Known limitations](#known-limitations)) |
    | `src_tes_service_name` | the name of your service (see [Names and organizations](../service-info.md#names-and-organizations)); default `TESP on SURF Research Cloud` |
    | `src_tes_organization_name`, `src_tes_organization_url` | the organization that hosts the service; default `SURF` and `https://www.surf.nl` |
    | `src_tes_environment` | `test` or `prod`; default `test` |
    | `src_tes_contact_url` | an `https://` or `mailto:` address where users reach you |

    Lists are comma-separated, without spaces. Without
    `src_tes_oauth_entitlements`, TESP-src admits the members of
    `ECP_CLN:EOC-Compute` and of `ECP_CLN:ADMIN`. The policy of the
    federation lets only members of `ECP_CLN:EOC-Compute` create tasks, so
    set the EOC-Compute value alone. To store task inputs and outputs on
    S3, also set the parameters `src_s3_*`; give the key pair from SRC's
    secret store, never as a plain value (see [Using
    S3][tesp-src-s3]).

3. Create a workspace from the catalog item. Size it for your largest
   task: every task runs on this one machine.

!!! warning "A new workspace gets a new address"
    The domain name of a workspace contains its name, and changes with
    every new workspace. Test on workspaces that you delete, and register
    only the one that you keep. The service ID is made from the domain
    name, so it changes too, and sync checks that the ID stays the same:
    the old registry entry can't sync with a new workspace. If you replace
    the workspace, import the new workspace's service info, and ask the
    admins to remove the old one.

## Deploy it elsewhere

TESP-src is written for SRC: it uses roles of SRC's `uusrc.general`
collection and the domain name that SRC sets for each workspace. It hasn't
been tested outside SRC. On other machines, the [TESP API
repository][tesp-api-cesnet] has a Docker Compose file that starts the API
and MongoDB (`docker compose up -d`), and a local Pulsar too
(`docker compose --profile pulsar up -d`); a batch system behind Pulsar is
yours to set up. For the ELIXIR On-Cloud, you then need what the TESP-src
gateway adds (its templates are in `templates/tesp-api/` of TESP-src):

- **A token check in front of TESP API.** Don't use TESP API's own OAuth2
  (`oauth.enable`) at `c3a9f23`: it accepts tokens of any issuer, as it
  takes the issuer from the token.
- **Service info of your Node.** TESP API serves a fixed service info,
  with the ID `fi.muni.cz.tesp` and the environment `dev`, which the
  registry refuses (see [Funnel, Poiesis and TESP
  API](../service-info.md#funnel-poiesis-and-tesp-api)).

## Authentication

With `src_tes_oauth_enabled`, the gateway asks a validator container about
every request except the service info and the API docs (Swagger UI at
`/tes/swagger-ui.html`). The validator accepts an LS Login access token
only if its issuer is exactly `https://login.aai.lifescience-ri.eu/oidc/`,
it is signed with a key that LS Login publishes, it is an access token
(`typ: at+jwt`) that hasn't expired, its `client_id` is listed, and LS
Login's user info for it lists one of the groups in
`eduperson_entitlement`. Keys and endpoints come from the configuration,
never from the token. The client must request the scope
`eduperson_entitlement`, and the group must be assigned to its facility
(see [Groups and facilities](../ls-login.md#groups-and-facilities)).

- **`401`:** no token, or a token that fails a check;
  `docker logs tesp-validator` on the workspace says which, without the
  token.
- **`403`:** a valid token of a user without the group (see [Checklist for
  a 403](../ls-login.md#checklist-for-a-403)).
- **`503`**, with `Retry-After`: LS Login can't be reached.
- **`429`:** more than 20 requests per second from one address, after a
  queue of 40, or more than 32 requests in progress at once.

Krini calls TES services from the user's browser, so the gateway answers
the preflight (`OPTIONS`) of the origins in `src_tes_cors_origins` itself,
and adds `Access-Control-Allow-Origin` to every answer, errors included.
Without it, Krini shows a network error.

For a valid token, the gateway calls TESP API with TESP API's own Basic
credentials, so TESP API sees every user as one user (see [Known
limitations](#known-limitations)). A revoked token works until it expires.
For all details, see [Access with LS Login][tesp-src-auth] in the TESP-src
README.

## Register it

TESP-src serves `GET /tes/v1/service-info` from the gateway, with the
values of your parameters. The ID is the workspace's domain name reversed,
with `.tes` appended; the type is `org.ga4gh` / `tes` / `1.0.0`; the version
is `tesp-api-<commit>`. This passes the [rules of this
deployment](../service-info.md#the-rules-of-this-deployment), so:

1. Check the service info, without a token:

    ```bash
    curl -fsS https://<HOST>/tes/v1/service-info | jq '{id, name, type,
      organization, environment, version}'
    ```

    where `<HOST>` is the domain name of your workspace.

2. Import `https://<HOST>/tes/v1/service-info` in the [Cloud
   Registry][elixir-cloud-registry] and keep sync on (see [Register by
   import, and keep sync
   on](../service-info.md#register-by-import-and-keep-sync-on)).
3. Check that the entry's **Service URL** is `https://<HOST>/tes/v1`,
   without `/service-info`: clients such as Krini use it as the base of
   the API.
4. Don't ask for verification yet: only TES services behind the
   [gateway](protes.md) are verified, so the entry stays unverified until
   TESP joins it (see [Registry entry](../policies.md#registry-entry)).

Krini offers only the TES services of the registry, so register the
service before you test it from Krini.

## Check it with a test task

Check what needs no token first:

```bash
B=https://<HOST>/tes/v1
curl -s -o /dev/null -w '%{http_code}\n' "$B/tasks"
curl -s -o /dev/null -w '%{http_code}\n' -X OPTIONS \
  -H 'Origin: https://portal.elixir-on.cloud' \
  -H 'Access-Control-Request-Method: POST' \
  -H 'Access-Control-Request-Headers: authorization,content-type' \
  -D - "$B/tasks" | tr -d '\r' | grep -iE '^access-control-allow-headers|^[0-9]{3}$'
```

The first prints `401`. The second prints the allowed headers, which must
include `authorization` and `content-type`, and then `204`. For the
second, `401` means
that the origin is missing from `src_tes_cors_origins`, and `405` that no
gateway answered: the workspace runs a commit without it.

Then, in the same shell, run a task with your own LS Login access token,
for example from your session in Krini. Read the token into a variable, so
that it stays out of the shell history, and pass the header via standard
input, so that it stays out of process listings:

```bash
read -rsp 'Token: ' TOKEN; echo
printf 'Authorization: Bearer %s\n' "$TOKEN" | curl -fsS -H @- \
  -H 'Content-Type: application/json' \
  -d '{"executors": [{"image": "alpine:3.20", "command": ["echo", "hello"]}]}' \
  "$B/tasks"
```

It prints the task's `id`. Check its state until it is `COMPLETE`, with
`<ID>` replaced by that `id`; the first task takes longer, as the image is
pulled:

```bash
printf 'Authorization: Bearer %s\n' "$TOKEN" | curl -fsS -H @- \
  "$B/tasks/<ID>?view=MINIMAL"
```

Then `unset TOKEN`. Never put a token on a command line, in a file or in a
ticket.

## Known limitations

As of December 2026, with TESP-src `44d1b5f` and TESP API `c3a9f23`:

- **No owner per task.** TESP API sees all token users as one user. Every
  user who gets in can list, read and cancel all tasks of the service,
  including other users' tasks. This breaks the rules that the creator of
  a task is its sole owner and that lists show only one's own tasks (see
  [Access control for compute](../policies.md#access-control-for-compute)),
  so the gateway doesn't send tasks to TESP. Don't put secrets in tasks.
  TESK and Poiesis enforce these rules themselves, and ask a decision
  service such as [tes-authz][tes-authz] (OpenID AuthZEN) who may create
  tasks; task ownership and tes-authz in TESP are future work.
- **No service client.** The gateway calls the Nodes with a token of its
  own client, and the policy has the Nodes accept that client's own ID as
  audience. TESP-src admits a service client
  (`src_tes_oauth_exempt_client_ids`) only together with an audience that
  names your service (`src_tes_oauth_exempt_audiences`), and refuses a
  client ID there, so that a token that the gateway got for another Node
  isn't accepted here. The gateway's tokens carry no such audience yet, so
  leave both empty.
- **TES 1.0.0.** TESP API reports TES 1.0.0. The GA4GH conformance suite
  ([openapi-test-runner][openapi-test-runner]) passes all 23 test files for
  TES 1.0.0 against a test deployment of TESP-src `44d1b5f`. For TES
  1.1.0, 5 fail: optional file types, `ignore_error`, filters by state and
  tag, and strict backend parameters. They are tracked in the fork
  ([mirelaminkova/tesp-api#2][tesp-api-fork-2]).
- **Tasks share a user.** All tasks run as the user `pulsar`, so a task can
  see and stop other tasks and reach Pulsar itself; the network fence
  protects the rest of the machine, not other tasks.
- **Restarts lose tasks.** TESP API doesn't pick up queued or running tasks
  after a restart. Redeploy only when no tasks are queued or running.
- **Admins can create tasks by default.** Without
  `src_tes_oauth_entitlements`, TESP-src also admits the members of
  `ECP_CLN:ADMIN`, while the policy lets only members of
  `ECP_CLN:EOC-Compute` create tasks. Set the EOC-Compute value alone (see
  [Deploy it on SURF Research Cloud](#deploy-it-on-surf-research-cloud)).
  The NL Node still runs with the default.

## In the ELIXIR On-Cloud

As of 2 December 2026:

| Node | TES API | Status |
|---|---|---|
| Netherlands (NL), on SURF Research Cloud | `https://surfendpoint.srcdevops.src.surf-hosted.nl/tes/v1` | TESP-src `44d1b5f`, TESP API `c3a9f23`; service info with the ID `nl.surf-hosted.src.srcdevops.surfendpoint.tes`, organization `SURF`, environment `test`; LS Login tokens of Krini's client only, for members of `ECP_CLN:EOC-Compute` or `ECP_CLN:ADMIN` (the default; the access control of this Node is discussed in [generic-issues#106][gi-106]); CORS for both addresses of Krini; in the registry since 20 November 2026; not behind the gateway |

Find the current entry in the [Cloud Registry][elixir-cloud-registry].

[gi-106]: <https://github.com/elixir-cloud-aai/generic-issues/issues/106>
[openapi-test-runner]: <https://github.com/ga4gh/openapi-test-runner>
[pulsar-docs]: <https://pulsar.readthedocs.io/>
[src-portal]: <https://portal.live.surfresearchcloud.nl/>
[tes-authz]: <https://github.com/elixir-cloud-aai/tes-authz>
[tesp-api-cesnet]: <https://github.com/CESNET/tesp-api>
[tesp-api-fork]: <https://github.com/mirelaminkova/tesp-api>
[tesp-api-fork-2]: <https://github.com/mirelaminkova/tesp-api/issues/2>
[tesp-src]: <https://github.com/mirelaminkova/TESP-src>
[tesp-src-44d1b5f]: <https://github.com/mirelaminkova/TESP-src/tree/44d1b5f>
[tesp-src-readme]: <https://github.com/mirelaminkova/TESP-src/blob/44d1b5f/README.md>
[tesp-src-auth]: <https://github.com/mirelaminkova/TESP-src/blob/44d1b5f/README.md#access-with-ls-login>
[tesp-src-catalog-item]: <https://github.com/mirelaminkova/TESP-src/blob/44d1b5f/README.md#using-the-catalog-item>
[tesp-src-fence]: <https://github.com/mirelaminkova/TESP-src/blob/44d1b5f/README.md#task-network-fence>
[tesp-src-limits]: <https://github.com/mirelaminkova/TESP-src/blob/44d1b5f/README.md#resource-limits>
[tesp-src-s3]: <https://github.com/mirelaminkova/TESP-src/blob/44d1b5f/README.md#using-s3>
