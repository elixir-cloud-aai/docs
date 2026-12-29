---
last_verified: null
---

# Policies and Requirements

## Synopsis

This page collects what the operator of a service in the ELIXIR On-Cloud
must and should do: how users log in, who may run jobs, how services are
registered and described, how they are secured and upgraded, which data
they may hold, and whom to contact. Each section links to the page with
the details and the steps.

The key words "MUST", "MUST NOT", "SHOULD", "SHOULD NOT" and "MAY" on this
page are to be interpreted as described in BCP 14 ([RFC 2119][rfc-2119],
[RFC 8174][rfc-8174]) when, and only when, they appear in all capitals, as
shown here. Every rule on this page has one of them; sentences without
one explain the rules or describe how the federation works.

The requirements apply to every service that a Node runs in the
federation: TES and WES services of compute Nodes, and the storage and TRS
services of data centres (see [Who can join](index.md#who-can-join)),
except where a section names the services it applies to.
Requirements specific to data nodes, for example, for DRS services, are not
written down yet.

!!! danger "An early-stage sandbox, not for production"
    The ELIXIR On-Cloud is at an early stage and not for production use.
    It MUST NOT be used for personal, sensitive or controlled-access data:
    it is a sandbox for demos and tests with synthetic or public data (see
    [Data](#data), which also says which identity of submitters the gateway
    can pass to the Nodes). Its security is still being improved.

--8<-- "includes/scope.md"

!!! info "If other pages differ"
    If another page of these docs describes other rules than this page,
    for example, other groups that can run jobs, follow this page.

## Authentication

These rules apply to the TES and WES services of a Node.

- Your service MUST require [LS Login](ls-login.md) access tokens for
  every endpoint except `GET /service-info` and the description of its
  API: no anonymous access to jobs or data. The issuer of LS Login is
  `https://login.aai.lifescience-ri.eu/oidc/`.
- `GET /service-info` MUST stay public: it answers without a token (see
  [Prepare Your Service Info](service-info.md#checklist)).
- The description of the API (the OpenAPI document and a Swagger UI or
  similar page that renders it) MAY stay public. It MUST describe only the
  API: no jobs, data, users or settings of the deployment.
- You SHOULD register **one LS Login client for each service**, and move
  it to the production environment of LS Login in time (see [Register
  your service](ls-login.md#register-your-service) and [Test and
  production](ls-login.md#test-and-production)). Its client secret MUST
  NOT be kept in a repository (see [Security](#security)). The LS Login
  [Terms of Use for Service Providers][ls-login-terms] apply to your
  service.

For the storage, TRS and DRS services of data centres, requirements are
not written down yet: follow [Tutorial: Onboard a Data
Centre](data-centre-onboarding-tutorial.md). What the data products
protect themselves depends on their version:

- **TRS-Filer 0.5.0** and earlier have no authentication: all of
  their endpoints, writes (`POST`, `PUT`, `DELETE`) included, are open to
  anyone who reaches them (see the [access
  control][trsfiler-access-control-050] page of 0.5.0). Their writes MUST
  be restricted in front of them (see [Security](#security)).
- **TRS-Filer from 0.6.0** (current release: 0.7.0) requires access tokens of
  the issuers that the deployment trusts for all writes, keeps reads public
  unless the deployment requires login for them, and has owners and
  maintainers of tools and admins (see its [access
  control][trsfiler-access-control] page). The [TRS-Filer of the
  deployment](services/trsfiler.md#in-the-elixir-on-cloud) runs 0.7.0.
- **DRS-Filer** has no release yet. On its default branch, writes require
  an access token and the admin role, and access URLs require login by
  default; owners and maintainers of objects are still missing
  ([drs-filer#92][drsfiler-92]). The data-centre tutorial doesn't cover it
  yet.

## Access control for compute

These rules apply to the TES and WES services of a Node. This page says
"jobs" for both: the tasks of a TES service and the workflow runs of a WES
service.

**Why these rules.** Later on, users might run jobs on sensitive or
controlled-access data. A job's inputs, outputs, logs, and even the fact
that a user ran it, can then be private information. The rules make sure
that such information doesn't leak to other users by mistake, and that a
malicious actor who gains admin rights can't read it either: each job is
visible to its creator only, and there is no admin view of other users'
jobs.

**Why service clients.** A gateway such as [proTES](services/protes.md)
sends jobs to the Nodes on behalf of its users. Eventually the gateway is
to pass each user's identity on to the Node with OAuth 2.0 token exchange
(RFC 8693), so that the Node sees, and checks, the user who created a job.
Token exchange with LS Login is still being tested (see [Token Exchange
Testbed](../demos/token-exchange-testbed.md)). Until it works, the gateway
authenticates at the Nodes with a token of its own (client credentials),
and the Nodes list it as a service client (see below).

Your service MUST enforce these rules:

- **Of the users, only members of the LS Login group
  `elixir:ECP_CLN:EOC-Compute` can create jobs.** LS Login releases the
  membership as the
  `eduperson_entitlement` value
  `urn:geant:lifescience-ri.eu:group:elixir:ECP_CLN:EOC-Compute#aai.lifescience-ri.eu`.
  The group is required only to create jobs. The parent group `ECP_CLN`
  grants nothing. A user's token without the group gets `403 Forbidden`
  when it creates a job. Listed service clients are the only exception
  (see below). Researchers apply for the group as described in [Compute
  access](ls-login.md#compute-access).
- **The creator of a job is its sole owner**, identified by the issuer
  and the subject of the token. The owner can use all other operations on
  their own jobs (get, list, cancel), also after their membership in the
  group was revoked. They still need a valid LS Login access token for
  these, as for every endpoint (see [Authentication](#authentication)).
- **Listing jobs shows only the caller's own jobs.** There is no admin
  view of other users' jobs, not even a list.
- **No sharing in your service.** Your service MUST NOT show a job, its
  inputs, outputs, logs or environment, to anyone but its owner, neither
  to the members of a group nor to admins. Accounting data without job
  content, such as the resources used per user, isn't a view of a job.
  Sharing is up to the clients: a client that wants it stores the job
  information it gets as the owner and shares it from there; the client
  is then responsible for who sees it.
- **Operators act through the infrastructure, not through the API.** You
  handle stuck or abusive jobs with the tools of your platform, for
  example, `kubectl`, and with logs that don't expose the data of jobs.
  Groups decide who may create jobs; they never widen who sees a job.
- **Service clients**, such as the [gateway](services/protes.md): your
  service recognises a service client by the issuer and its `client_id`,
  from an explicit allow list, and accepts as audience (`aud`) that
  client's own client ID. A listed client stands in for the
  `EOC-Compute` group when it creates jobs and, as their creator, owns
  them: it can get, list and cancel its own jobs, and nothing beyond, no
  other users' jobs and no admin rights. To your service, all jobs that
  the gateway creates belong to the gateway; the gateway itself keeps
  apart which of its users created which job. The client ID of the gateway
  is on its [service page](services/protes.md#in-the-elixir-on-cloud);
  ask the [admins][elixir-on-cloud-email] for any other client IDs to
  list (see [Get added behind the
  gateway](node-onboarding-tutorial.md#7-get-added-behind-the-gateway)).
  Service clients might stay supported after the move to token exchange, for
  tests, for example, automated end-to-end smoke tests across the federation.

How far each TES product can enforce these rules today, and how to
configure it, is in [Enable LS Login and ECP_CLN
access](node-onboarding-tutorial.md#3-enable-ls-login-and-ecp_cln-access)
of the Node tutorial. Before you join with a product that can't enforce
them, you MUST ask the [admins][elixir-on-cloud-email].

## Registry entry

- Each GA4GH API service that your Node offers to the federation, for example,
  TES, WES or TRS services, MUST be registered in the [Cloud
  Registry][elixir-cloud-registry].
- You SHOULD **register by importing the service's service info, and keep
  sync on**, so that the entry follows your service. Enter the values by
  hand only as the [fallback](service-info.md#manual-entry-the-fallback).
  See [Using the Cloud
  Registry](using-cloud-registry.md#registering-a-service).
- **The entry is yours.** Whoever registers a service owns its entry and
  MUST keep it up to date: end every upgrade, move or change of your
  service by updating its entry, or by checking that sync did (see [After
  a deployment or an
  upgrade](using-cloud-registry.md#after-a-deployment-or-an-upgrade)). The
  admins don't edit other operators' entries.
- If your service is to be part of the federation, you MUST ask the
  [admins][elixir-on-cloud-email] to verify your entry, and again after you
  changed its URL or API type, which removes the verification. What they
  check is in [What the admins
  check](using-cloud-registry.md#what-the-admins-check). You SHOULD NOT
  ask for the verification of a service that you register only for tests,
  or that isn't to join the federation yet: its entry stays unverified.

## Service info

Your service's `GET /service-info` describes it to the registry and to
users. It MUST follow the base `Service` model of the [GA4GH service
info specification][ga4gh-service-info]: the import of the registry needs
`id`, `name`, `type`, `organization` and `version`. It also MUST pass
the rules of this deployment, which the registry publishes in its own
service info (see [The rules of this
deployment](service-info.md#the-rules-of-this-deployment)). In short:

- the endpoint answers without a token, without redirects, at an `https`
  URL with a valid certificate and public addresses only;
- `id` identifies your service in the registry:
    - unique: no other entry in the registry has it; the import refuses an
      `id` that is taken;
    - stable: it stays the same across upgrades and moves of your service;
      sync checks that it doesn't change;
    - in reverse domain notation of a domain that your organisation
      controls, followed by a name for the service, for example, `org.example.tes`
      for a TES service of `example.org`;
    - not the default of your product (for example, `org.ga4gh.funnel`), which
      every installation of the product reports;
- `organization` names your Node, not the product's project;
- `environment` is `prod` for a production service or `test` for a test
  service; the registry refuses any other value, for example, `dev`;
- `type` is one of the types that the admins registered, with `group`,
  `artifact` and `version` written exactly as registered, for example, `tes`, not
  `TES` (see [The rules of this
  deployment](service-info.md#the-rules-of-this-deployment) and the
  [checklist](service-info.md#checklist));
- `contactUrl` says where users get support.

You SHOULD go through the [checklist](service-info.md#checklist) before you register,
and see [Setting it per product](service-info.md#setting-it-per-product)
for products whose service info can't be set yet.

## Addresses and TLS

- Your services MUST answer at `https` URLs with a valid certificate for
  the host: the Cloud Registry accepts `https` URLs only.
- Your services MAY use any address of your own, but MUST NOT use names
  under `elixir-on.cloud`: those are for central services only (see
  [Central Addresses](addresses.md)).
- An FTP server for the files of tasks MUST require FTP over TLS
  (FTPS; see [vsftpd (FTP)](onboarding.md#vsftpd-ftp)).

## Security

- Secrets, such as client secrets and storage credentials, MUST NOT be
  kept in repositories or in values files that you commit: pass them at
  deploy time, for example, from a secret store (see [LS Login](ls-login.md)).
- Before you install a release, you SHOULD check that its release
  workflow built and signed it, as the tutorials show for the charts of
  TESK and TRS-Filer (see [Install TESK](node-onboarding-tutorial.md#install-tesk)
  and [Download and check the
  chart](data-centre-onboarding-tutorial.md#download-and-check-the-chart)).
- You SHOULD scan the images of your services for known
  vulnerabilities, and upgrade when a scan finds a critical or high
  vulnerability that a fix exists for.
- Everyone who can create tasks on a TES service can run any image with
  any command on your cluster: you SHOULD read the security notes in the
  docs of your product, for example, the [trust implications][tesk-api-claim-security] of
  tesk-api.
- A TRS-Filer 0.5.0 or earlier, which has no authentication, MUST be
  set up so that only trusted clients can write (`POST`, `PUT`, `DELETE`),
  for example, by your Ingress controller or a proxy (see [Ingress and
  Route][trsfiler-ingress-050] of 0.5.0), or be upgraded to 0.6.0 or
  later (see [Tutorial: Onboard a Data
  Centre](data-centre-onboarding-tutorial.md#3-deploy-trs-filer), which
  deploys 0.6.0, and the [release notes of
  0.7.0](https://github.com/elixir-cloud-aai/trs-filer/releases/tag/v0.7.0)
  for the changes since). From 0.6.0,
  TRS-Filer requires access tokens for writes itself (see
  [Authentication](#authentication)).
- You SHOULD report security problems of ELIXIR On-Cloud software
  privately, as its [security policy][security-policy] describes, not in
  public issues.

## Upgrades

- You SHOULD upgrade your services with the upgrade notes of each
  product, for example, those of [TESK][tesk-upgrading], and MUST end each
  upgrade with the [registry step](#registry-entry) above.
- You MAY install [Pubgrade-Sidecar][sidecar-docs], which rolls out new
  releases of a service when the central Pubgrade notifies it. Install it
  as described
  in [Automatic upgrades with
  Pubgrade-Sidecar](node-onboarding-tutorial.md#8-optional-automatic-upgrades-with-pubgrade-sidecar),
  and ask the [admins][elixir-on-cloud-email] to subscribe it. [Automatic
  Upgrades](automatic-upgrades.md) explains how to restrict it to the
  patch releases of the minor release that you run, and how to roll back.

## Data

- **The ELIXIR On-Cloud is a sandbox for demos and tests with synthetic or
  public data.** Your services MUST NOT hold personal or other sensitive
  data for the federation: in jobs, inputs, outputs, tools or workflows.
  The gateway itself can pass the identity of the users who submit jobs
  through it to the Nodes (see [Identity of submitters at the
  Nodes](#identity-of-submitters-at-the-nodes)).
- For the background of working with sensitive data, that is, legal
  frameworks, Secure Processing Environments (SPEs) and the ways to reach
  data, see [Sensitive Data](../partners-and-developers/sensitive-data.md).
  For analyses of encrypted files through the gateway, see [Crypt4GH with
  proTES](../researchers/crypt4gh-with-protes.md).

### Identity of submitters at the Nodes

This section tells users of the TES gateway, [proTES](services/protes.md),
which data about them the gateway can pass to the Nodes, to whom and why.

!!! note "Switched on since 3 December 2026"
    The gateway of this deployment passes the identity of submitters since
    3 December 2026 ([generic-issues#190][gi-190]). Tasks that it sent
    before carry no such tags.

!!! note "Best guesses for an early testing environment"
    The ELIXIR On-Cloud is a best-effort early testing environment that a
    handful of developers use. The answers in this section that are marked
    "best guess" are the operators' best guesses. A data protection
    officer, ELIXIR or the Nodes haven't reviewed them.

**What is passed.** The gateway sends tasks to the Nodes with credentials
of its own, a token of its own LS Login client or an API key, so the Nodes
see the gateway, not the user (see [Access control for
compute](#access-control-for-compute)). From
proTES 0.8.0, the gateway can add the identity of the user who submitted a
task to the task, as task tags, for each TES service that it is set up
for. Each task that the gateway sends to such a TES service then carries
these tags:

| Tag | Value |
|---|---|
| `submitter.iss` | The issuer of the user's token: `https://login.aai.lifescience-ri.eu/oidc/` for LS Login. For a user named by a service client, the issuer of the client. |
| `submitter.sub` | The user's subject: the `sub` claim of the user's token, or the user that a service client named (for example, a workflow engine that runs a user's workflow). Missing for a service client that names no user. |
| `submitter.sub_source` | `token` if `submitter.sub` comes from the user's own token, `service_client` if a service client named the user. Missing without `submitter.sub`. |
| `submitter.client_id` | The client that the token was issued to, for example, Krini or a workflow engine. |

**What isn't passed.** For `submitter.sub`, the gateway takes the `sub`
claim, never another claim such as an e-mail address. As identity, it
never adds names, e-mail addresses, groups or tokens. It never relays tags
under `submitter.` that a client sends, so that nobody can pass another
identity off as the one that the gateway sends. The gateway doesn't filter
the tasks themselves: whatever you put in a task, for example, in its
name, command or other tags, reaches the Node as you sent it.

**Personal data.** The subject of a user is personal data, even though it
is a persistent pseudonymous identifier: it is the same in every task of
the user.

**To whom.** The Nodes whose TES services the gateway sends tasks to, and
only for the TES services that it is set up for. Since 3 December 2026,
the gateway passes the tags to all the TES services that it sends tasks to:
the TESK and the Poiesis of the FI Node, at CSC, the TESK and the
Poiesis of the CZ Node, at CERIT-SC, and, since it was added on the same
day, the TESK of the DE Node, at the Berlin Institute of Health at
Charité (BIH), and, since it was added on 11 December 2026, the TESK that
JAN DIGITRUST operates (see
[proTES](services/protes.md#in-the-elixir-on-cloud)). Each Node decides how
long it keeps the tags and who can see them; TES services keep tasks, with
their tags, until they are deleted. At a Poiesis, the tasks of the gateway
belong to the LS Login account that owns the gateway's API key, the
account of the gateway's maintainer: whoever has access to that account at
Poiesis sees these tasks, with their tags (see [API keys for
Poiesis](services/protes.md#api-keys-for-poiesis)).

**Why.** For accounting and audit only: who used how much, and whom to ask
about a task. The tags give no access: to the TES service of a Node, the
task belongs to the gateway (at a Poiesis, to the owner of its API key),
not to the user (see [Access control for
compute](#access-control-for-compute)). They aren't meant for
authorization either: any caller can send tags under `submitter.` to a TES
service directly, so they only attribute the tasks of the gateway.

**Legal basis (best guess).** Legitimate interest (Art. 6(1)(f) GDPR), in
the accounting and audit of a shared test service.

**Controller (best guess).** The operators of the ELIXIR On-Cloud, whom
you reach at [cloud-service@elixir-europe.org][elixir-on-cloud-email]. The
controller isn't formally determined yet.

**Other notices.** The [privacy policy of the ELIXIR On-Cloud
website][eoc-privacy] covers the website only. The Nodes have general
privacy notices of their own: [CSC][csc-privacy] for the FI Node, and
[Masaryk University][muni-privacy], which runs CERIT-SC, for the CZ Node;
BIH publishes its own on its website for the DE Node. These may not cover
this use.

**Your questions and rights.** For questions about the tags, and to use
your rights under the GDPR, write to
[cloud-service@elixir-europe.org][elixir-on-cloud-email]. For what a Node
does with the tags, ask it at the `contactUrl` of its service info. The
details are in [User identity at TES instances][protes-identity-tags] of
the proTES docs.

**Next steps.** Once the gateway passes each user's own identity to the
Nodes with token exchange ([proTES#501][protes-501]), and the system is
tested internally, the operators will raise these questions with ELIXIR
and the Nodes and ask for guidance.

## Support and contact

- You SHOULD write to the admins at
  [cloud-service@elixir-europe.org][elixir-on-cloud-email] before you
  start, and tell them about each new service: they answer your questions
  and verify your entry.
- When you join, you SHOULD give the admins a security contact: an
  e-mail address at which they can reach you about security problems of
  your services.
- You SHOULD give your users a place to get support: the `contactUrl` of
  your service info.
- You MAY ask questions in the [Q&A forum][elixir-on-cloud-forum].

## Onboarding steps

The steps sum up the rules above in the order of onboarding; they add no
rules of their own.

1. Read this page, and write to the [admins][elixir-on-cloud-email],
   ideally with a security contact (recommended, see [Support and
   contact](#support-and-contact)).
2. Follow [Onboarding](onboarding.md), or step by step [Tutorial: Onboard a
   Node](node-onboarding-tutorial.md) for compute and [Tutorial: Onboard a
   Data Centre](data-centre-onboarding-tutorial.md) for storage, tools and
   workflows.
3. Set up authentication and access control as [above](#authentication).
4. [Prepare the service info](service-info.md), register the service by
   import with sync on, and, if it is to join the federation, ask for
   verification.
5. To join the gateway, agree with the admins how it authenticates at your
   service (see [Get added behind the
   gateway](node-onboarding-tutorial.md#7-get-added-behind-the-gateway)).
6. Keep the service and its registry entry up to date.

[drsfiler-92]: <https://github.com/elixir-cloud-aai/drs-filer/issues/92>
[ga4gh-service-info]: <https://github.com/ga4gh-discovery/ga4gh-service-info>
[csc-privacy]: <https://csc.fi/en/security-privacy-data-policy-and-open-source-policy/privacy/>
[eoc-privacy]: <https://elixir-on.cloud/privacy>
[gi-190]: <https://github.com/elixir-cloud-aai/generic-issues/issues/190>
[muni-privacy]: <https://www.muni.cz/en/about-us/official-notice-board/personal-data-protection>
[protes-501]: <https://github.com/elixir-cloud-aai/protes/issues/501>
[protes-identity-tags]: <https://protes.readthedocs.io/en/latest/access-control/#user-identity-at-tes-instances>
[ls-login-terms]: <https://www.lifescience-ri.eu/terms-of-use-for-service-providers/>
[rfc-2119]: <https://www.rfc-editor.org/rfc/rfc2119>
[rfc-8174]: <https://www.rfc-editor.org/rfc/rfc8174>
[security-policy]: <https://github.com/elixir-cloud-aai/.github/blob/main/SECURITY.md>
[sidecar-docs]: <https://pubgrade.readthedocs.io/en/latest/sidecar/>
[tesk-api-claim-security]: <https://tesk.readthedocs.io/en/latest/tesk-api/access-control/#trust-implications>
[tesk-upgrading]: <https://tesk.readthedocs.io/en/latest/upgrading/>
<!-- historical -->
[trsfiler-access-control-050]: <https://trs-filer.readthedocs.io/en/v0.5.0/access-control/>
[trsfiler-access-control]: <https://trs-filer.readthedocs.io/en/v0.7.0/access-control/>
<!-- historical -->
[trsfiler-ingress-050]: <https://trs-filer.readthedocs.io/en/v0.5.0/deployment/#ingress-and-route>
