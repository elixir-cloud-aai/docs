---
last_verified: 2026-12-29
---

# proWES

[proWES](https://github.com/elixir-cloud-aai/proWES) is a gateway for
[GA4GH WES][ga4gh-wes] services. Clients send their workflow runs to proWES
as to any WES service; proWES forwards each run to one of the WES services
in its configuration and tracks its state. It serves WES 1.1.0 and forwards
to services of WES 1.0 and 1.1.

As of December 2026, the current release is [proWES 0.20.0][prowes-release],
the first one of the rebuilt code. The ELIXIR On-Cloud doesn't run proWES at
the moment: its old deployment, of an earlier version, was switched off on
29 December 2026. A new one is planned, without a date yet.

!!! warning "Every holder of an accepted token can start runs"
    By default, proWES checks that a token is valid, but not who its holder
    is: rules for groups or roles are neither set up nor documented yet
    ([proWES#48][prowes-48]). It sends the
    runs to the WES services with credentials of its own, without naming
    the user, so a WES service's own restrictions to certain users or
    groups don't apply to runs that come through proWES. Until proWES has
    access control:

    - Don't connect WES services that only certain users or groups may use,
      neither directly nor through a service registry: a registry entry
      connects all matching verified WES services of that registry,
      also ones registered later.
    - Restrict at your identity provider who can get tokens that proWES
      accepts.

    See [Who can start runs][prowes-who-can-start-runs] in the proWES docs.

## Role in the deployment

proWES is planned to sit in front of the WES services of the Nodes, as
[proTES](protes.md) does for their TES services.

## What it does today

- **Choice of the WES service:** each run goes to the first service in the
  configuration that can run it, by its WES version only: runs that name
  their workflow engine need a service of WES 1.1. If that service certainly
  didn't get the run, for example, because it refuses connections, the run
  goes to the next one. proWES doesn't choose by workflow type or engine
  yet: a run may go to a service that doesn't support its workflow
  language, and then fails. Plugins for routing, as proTES has them, are
  planned ([proWES#121][prowes-121]). See [WES versions][prowes-versions].
- **Credentials:** by default, proWES authenticates at the WES services with
  tokens of its own client (OAuth 2.0 client credentials). It never passes
  on the user's token. See [Credentials of WES
  instances][prowes-credentials].
- **Runs of users:** only the user who started a run can list, read and
  cancel it at proWES; runs can't be shared.

## Known limitations

Besides the missing access control and routing, proWES 0.20.0 has these
limitations:

- It tracks a limited number of runs at a time, for all users together (10
  with the defaults of the Helm chart). Further runs stay `UNKNOWN` until
  others end (see [Number of tracked runs][prowes-tracked-runs]).
- After a worker is stopped or replaced, tracking of its runs goes on only
  after about 5 minutes by default (see [Restarts of the
  worker][prowes-restarts]).
- If the answer of a WES service to a new run gets lost, for example, after
  a timeout, the run may execute there without proWES tracking it
  ([proWES#143][prowes-143]).
- Outputs and logs that don't fit into a run document of 16 MiB are left
  out.

## Docs

- [proWES docs][prowes-docs]
- [Deployment (Helm chart)][prowes-deployment]
- [Upgrading][prowes-upgrading]: from versions before 0.20.0, almost every
  part of a deployment changes, and there is no rolling upgrade
- [Release notes][prowes-release]

[prowes-48]: <https://github.com/elixir-cloud-aai/proWES/issues/48>
[prowes-121]: <https://github.com/elixir-cloud-aai/proWES/issues/121>
[prowes-143]: <https://github.com/elixir-cloud-aai/proWES/issues/143>
[prowes-credentials]: <https://prowes.readthedocs.io/en/v0.20.0/access-control/#credentials-of-wes-instances>
[prowes-deployment]: <https://prowes.readthedocs.io/en/v0.20.0/deployment/>
[prowes-docs]: <https://prowes.readthedocs.io/en/v0.20.0/>
[prowes-release]: <https://github.com/elixir-cloud-aai/proWES/releases/tag/v0.20.0>
[prowes-restarts]: <https://prowes.readthedocs.io/en/v0.20.0/operations/#restarts-of-the-worker>
[prowes-tracked-runs]: <https://prowes.readthedocs.io/en/v0.20.0/operations/#number-of-tracked-runs>
[prowes-upgrading]: <https://prowes.readthedocs.io/en/v0.20.0/upgrading/#to-version-0200-foca-023>
[prowes-versions]: <https://prowes.readthedocs.io/en/v0.20.0/wes-versions/#routing>
[prowes-who-can-start-runs]: <https://prowes.readthedocs.io/en/v0.20.0/access-control/#who-can-start-runs>
