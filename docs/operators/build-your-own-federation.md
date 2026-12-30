---
last_verified: null
---

# Build Your Own Federation

## Synopsis

This page is for architects who want to set up a federation of their own
with the products and patterns of ELIXIR On-Cloud: a research
infrastructure, a consortium, a national network or a company that runs
compute at several sites and wants analyses to travel to the data. It
names the parts that a federation needs, explains the trust model that
holds them together, gives an order in which to stand them up, and says
what isn't covered yet. Each part links to the pages and product docs with
the details.

All products on this page are open source and generic: none of them needs
ELIXIR, a particular identity provider or the services of the ELIXIR
On-Cloud. The ELIXIR On-Cloud deployment, which these docs describe
elsewhere, is one example of such a federation, a demonstrator. Where this
page mentions it, it is only to show how one deployment chose its
settings. These docs are licensed CC0, so you may copy and adapt any page,
for example, [Policies and Requirements](policies.md), for your own
federation.

## Join or build your own

| You want to | Then |
|---|---|
| Offer compute or data to the users of the ELIXIR On-Cloud, with its identity provider, its policies and its admins | Join it: see [Onboarding](onboarding.md) and [Tutorial: Onboard a Node](node-onboarding-tutorial.md). |
| Serve a community with its own identity provider, its own rules for who may run jobs, or its own legal framework | Build your own, with this page. |
| Work with personal, sensitive or controlled-access data | Build your own, with the safeguards that your data need. The ELIXIR On-Cloud is a sandbox for synthetic or public data only (see [Data](policies.md#data) and [Sensitive Data](../partners-and-developers/sensitive-data.md)). |
| Try the products before you decide | Use the [demos and testbeds](../demos/index.md), most of which run on your computer. |

A Node can take part in more than one federation: register its services in
the registry of each federation, and accept the access tokens of each
federation's identity provider where the product supports several issuers,
for example, TESK with several entries in `auth.issuers` (see
[TESK](services/tesk.md#access-control)). Keep each federation's rules for
who may create jobs apart.

## What a federation needs

| Part | Role | Products | Docs |
|---|---|---|---|
| Identity provider | Logs users in, issues access tokens to users and services, and releases group memberships (entitlements) that decide who may run jobs | Any OpenID Connect provider that issues JWT access tokens with an audience (`aud`) and releases groups in the token or at its user info endpoint; the ELIXIR On-Cloud uses LS Login | [LS Login](ls-login.md), as an example of how a provider releases groups |
| Compute Nodes | Run the jobs: tasks through TES, workflow runs through WES | TES: [TESK](services/tesk.md), [Poiesis](services/poiesis.md), [Funnel](services/funnel.md); WES: [WESkit](services/weskit.md), [Conquest][conquest] | [Services](services/index.md), [Tutorial: Onboard a Node](node-onboarding-tutorial.md) |
| Decision service | Decides who may create tasks at a TES service, by a policy of the operator, through a standard request (OpenID AuthZEN) | [tes-authz][tes-authz], which TESK runs as a sidecar and Poiesis can call | [tes-authz docs][tes-authz-docs] |
| Storage | Holds the inputs and outputs of tasks | Any S3 service, for example, MinIO, or FTP over TLS | [Deploy storage](onboarding.md#2-deploy-storage) |
| TES gateway | One TES endpoint for clients in front of the TES services of all Nodes; places each task on one of them | [proTES](services/protes.md) | [proTES docs][protes-docs] |
| WES service across Nodes | Runs workflows and sends their tasks to a TES service, which can be the TES gateway | [Conquest][conquest], with remote TES endpoints; [proWES](services/prowes.md), a WES gateway in front of several WES services, without access control by group yet | [Federation: Remote TES Endpoints][conquest-federation] in the Conquest README |
| Service registry | Lists the federation's services, so that people and gateways can find them; its admins verify the services that belong to the federation | [Cloud Registry](cloud-registry.md) with the Cloud Registry UI | [Using the Cloud Registry](using-cloud-registry.md), [Prepare Your Service Info](service-info.md) |
| Portal | Lets users log in, choose services from the registry, and run and follow their jobs in the browser | [Krini][krini], built with [Cloud Components](../partners-and-developers/packages.md) | [Krini's operator guide][krini-operator-guide] |
| Command line | Lets users and scripts reach the same services from a terminal | `ga4gh-cli` of the GA4GH SDK | [Use the Command Line](../researchers/cli.md) |
| Tools and workflows (optional) | Serves tool and workflow descriptions | [TRS-Filer](services/trsfiler.md) | [Tutorial: Onboard a Data Centre](data-centre-onboarding-tutorial.md) |
| Automatic upgrades (optional) | Rolls out the patch releases of a product at every Node that subscribed to it | [Pubgrade and Pubgrade-Sidecar](automatic-upgrades.md) | [Automatic Upgrades](automatic-upgrades.md) |
| Federated learning (optional) | Trains a model at several sites through WES and TES, so that only model updates leave the sites | The NVFlare testbed, a sandbox rather than a product | [NVFlare Testbed](../demos/nvflare-wes-testbed.md) |

To build services or front ends of your own for the same APIs, see
[Packages](../partners-and-developers/packages.md).

## Trust model

The parts above trust each other only as far as this section says. Read it
before you choose your settings: most of them express one of these rules.

### Every service checks tokens itself

Each service validates every access token on its own: the signature
against the keys of the issuer, the issuer, the expiry and the audience. No
service accepts another service's word for who a user is. Keep the list of
issuers that a service trusts short; in most federations it holds one
identity provider. A user's token is accepted only if its audience names a
client that the service expects, for example, the portal's client ID (see
[Access control](services/tesk.md#access-control) of TESK).

### Groups decide who creates jobs, owners decide who sees them

- Membership of a group, which the identity provider releases, decides who
  may **create** jobs. Nothing else depends on it.
- The creator of a job is its **sole owner**, identified by the issuer and
  the subject of the token. Only the owner can get, list and cancel the
  job, also after leaving the group.
- There is **no admin view** of other users' jobs, and no sharing in the
  services: sharing belongs in clients, which then answer for whom they
  show a job to. Operators handle stuck or abusive jobs through their
  platform, for example, with `kubectl`. The admins of a proTES gateway get
  only anonymous totals of the resources that jobs used, and execution
  reports without user identifiers (see [Roles][protes-roles] in the proTES
  docs).

These rules keep the inputs, outputs and logs of jobs, and even the fact
that a user ran one, from leaking to other users or to someone who gains
admin rights. The ELIXIR On-Cloud's version of them, with its group names,
is in [Access control for compute](policies.md#access-control-for-compute);
with tes-authz, a TES service asks the decision service only who may create
a task, and keeps get, list and cancel to the owner itself (see the
[tes-authz specification][tes-authz-spec]).

### Gateways find and try, backends decide

A gateway such as proTES acts for its users, like a mail client: it finds
TES services, picks one and keeps track of the task. It may refuse
requests itself, for example, from users outside the group, but it never
grants access to a TES service: each TES service decides on its own who
may run what there.

Along a chain, for example, client to WES service to TES gateway to TES
service, each hop may narrow the set of services that a job may go to,
never widen it:

- A user or client can pin a task to one TES service (see [Pinning tasks
  to a TES instance][protes-pinning] in the proTES docs).
- The gateway uses only the TES services that its operator listed, or the
  services that the admins of a registry verified (see [Discovery in a
  service registry][protes-discovery]).

Passing a user's choice of services on to a downstream gateway, so that
the rule holds over every hop of a chain, is designed but not implemented
yet ([foca#528][foca-528]).

### Service clients until token exchange

Today a gateway doesn't forward its users' tokens. It authenticates at the
TES services with credentials of its own, for example, a token of its own
client (OAuth 2.0 client credentials). Each TES service then lists the
gateway as a **service client**: it recognises the client by its issuer
and client ID, from an explicit allow list, and accepts the client's own ID
as audience. A service client may create jobs in place of the group
membership and owns the jobs that it creates; it gets no other rights. The
gateway itself keeps apart which of its users created which task (see
[Service clients][protes-service-clients] and [Credentials of TES
instances][protes-credentials] in the proTES docs).

What this means for your federation:

- To a TES service, all tasks of the gateway belong to the gateway. The
  gateway can add the identity of the submitter to each task as tags, for
  accounting and audit, never for access control (see [User identity at
  TES instances][protes-identity-tags]). Decide, and tell your users, which
  Nodes see these tags, as the ELIXIR On-Cloud does in [Identity of
  submitters at the Nodes](policies.md#identity-of-submitters-at-the-nodes).
- With discovery, the gateway sends its own credentials to every service
  that the registry verified. Verifying a service is therefore a trust
  decision: verify only services whose operators you know.
- Products that don't accept service clients need a stand-in. Poiesis
  accepts API keys instead, which belong to the person who minted them
  (see [API keys for Poiesis](services/protes.md#api-keys-for-poiesis)).

### The registry admins are your trust anchor

Anyone can register a service; only the admins of your registry verify it.
Verified means that the registry knows and trusts whoever registered the
service, not that the service is safe as it runs now (see [Verified
services](using-cloud-registry.md#verified-services)). Write down what your
admins check before they verify a service, as [What the admins
check](using-cloud-registry.md#what-the-admins-check) does for the ELIXIR
On-Cloud.

### Releases are checked, secrets stay out of repositories

Install releases whose signatures you checked, scan the images that you
run, and pass secrets at deploy time, never in committed values files (see
[Security](policies.md#security)).

## Steps to stand one up

The steps follow the order in which the parts depend on each other. Each
step ends with a check, so that you find a problem where it starts.

1. **Write your policies.** Decide who may join as a Node, who may run
   jobs, which data the federation may hold and whom operators contact.
   Start from [Policies and Requirements](policies.md) and replace the
   ELIXIR On-Cloud's identity provider, groups and contacts with yours.
2. **Set up the identity provider.** Create a group for the people who may
   run jobs. Register one client per service, one for the portal, and one
   for the gateway that may use client credentials. Make sure that the
   provider releases the group to the clients that need it: a provider may
   release a group only to the clients it is assigned to, as LS Login does
   (see [Groups and facilities](ls-login.md#groups-and-facilities)).
   **Check:** a token of a group member, issued to the portal's client,
   carries the portal's client ID as audience, and the group is in the
   token or at the user info endpoint.
3. **Deploy the Cloud Registry.** Set your identity provider, your admins,
   the service types and environments that you accept, and the front end
   (see the [Cloud Registry docs][cr-docs] and the settings of the ELIXIR
   On-Cloud's registry on [Cloud Registry](cloud-registry.md), as an
   example). **Check:** you can log in to the front end and switch to admin
   mode.
4. **Deploy the first Node.** Install a TES service with your issuer, the
   portal's and the gateway's client IDs as audiences, and a decision
   service whose policy requires your group to create tasks; give it S3
   storage. Follow [Tutorial: Onboard a Node](node-onboarding-tutorial.md)
   with your own values in place of LS Login's: for TESK, [Install
   TESK](node-onboarding-tutorial.md#install-tesk); for Poiesis, its guide
   to [OIDC federations][poiesis-federations]. **Check:** a member's task
   completes, a non-member's token gets `403 Forbidden` when it creates a
   task, and another user's token doesn't find the task (see [Check it with
   a test task](node-onboarding-tutorial.md#4-check-it-with-a-test-task)).
5. **Register and verify the Node's services.** Set the service info,
   register each service by import with sync on, and verify it as an
   admin (see [Prepare Your Service Info](service-info.md) and [Using the
   Cloud Registry](using-cloud-registry.md)). **Check:** the entry is
   verified and synced.
6. **Deploy the TES gateway.** Install proTES with your issuer and
   audiences, map your group to its role `user` and a group of admins to
   its role `admin` (the Helm chart asks for one, unless you set
   `require_admin: false`; see [Roles][protes-roles]), and give it its TES
   services: listed in its configuration, or discovered from the verified
   entries of your registry, each with its credentials (see the [proTES
   docs][protes-docs] and [Get added behind the
   gateway](node-onboarding-tutorial.md#7-get-added-behind-the-gateway)).
   Each Node lists the gateway's client as a service client. Ask each
   Node's operators what a `503 Service Unavailable` of their TES service
   means: by default, the gateway then sends the task to the next TES
   service. If the first one may have created the task all the same, as
   Poiesis may, set `refusalStatuses: []` for it, so that no task runs
   twice (see [TES instances][protes-tes-instances]). If tasks may wait for
   more than an hour at a Node, for example, in a batch queue, raise
   `max_queued_time`: the gateway cancels tasks that wait longer (see [Task
   tracking][protes-task-tracking]). Register the gateway in your registry.
   **Check:** a member's task sent to the
   gateway completes at a Node, and the gateway's service info lists the
   TES services that it uses.
7. **Add the next Nodes.** Repeat steps 4 and 5 at each site. Write your
   own onboarding page for Node operators, for example, from
   [Onboarding](onboarding.md). **Check:** a task pinned to each Node
   through the gateway completes.
8. **Add workflows (optional).** Run a WES service at a Node, for example,
   WESkit, or run Conquest with authentication on and the gateway as its
   remote TES endpoint, so that its workflows' tasks reach all Nodes (see
   [Federation: Remote TES Endpoints][conquest-federation]). Register it.
   **Check:** a small workflow completes and its tasks show up at the
   Nodes.
9. **Deploy the portal.** Install Krini with your identity provider in its
   login providers and your registry as the source of services (see
   [Login][krini-login] in Krini's operator guide). Add Krini's client ID
   to the audiences of the gateway and the services that users reach from
   the browser, and allow the portal's origin (CORS) at those services.
   **Check:** a member logs in, sees the services from the registry, and
   runs a task and a workflow.
10. **Add the optional parts.** Tools and workflows with TRS-Filer (see
    [Tutorial: Onboard a Data
    Centre](data-centre-onboarding-tutorial.md)); a choice for users of
    which TES services the gateway tries first (see [Offer routing
    presets](services/protes.md#offer-routing-presets)); automatic upgrades with
    a Pubgrade of your own and a sidecar at each Node (see [Automatic
    Upgrades](automatic-upgrades.md)); federated learning with the
    [NVFlare Testbed](../demos/nvflare-wes-testbed.md).

For a first look at how the parts fit together, see [Tutorial: End to End
Across Nodes](../researchers/tutorial-end-to-end.md), which runs tasks,
workflows and a federated learning run through the ELIXIR On-Cloud's
services.

## What isn't covered yet

As of December 2026:

- **Token exchange.** The gateway can't yet pass each user's own identity
  to the Nodes with OAuth 2.0 token exchange (RFC 8693): it uses service
  clients and API keys instead (see [Service clients until token
  exchange](#service-clients-until-token-exchange)). Token exchange is
  being tested ([Token Exchange Testbed](../demos/token-exchange-testbed.md),
  [proTES#501][protes-501]).
- **Trust over a whole chain.** Passing a user's choice of services from
  one gateway to the next is designed, not implemented
  ([foca#528][foca-528]).
- **Slim gateways.** proTES and proWES keep a database and workers of
  their own today. Gateways without them, which answer every request from
  the request, their configuration and the backends, are planned, proWES
  first ([proWES#130][prowes-130]).
- **A WES gateway for certain users only.** [proWES](services/prowes.md)
  can't restrict yet who may start runs, and doesn't choose WES services by
  workflow type; Conquest covers workflows across Nodes through the TES
  gateway in the meantime.
- **Automatic upgrades with your own Pubgrade.** The release workflows of
  the products notify the ELIXIR On-Cloud's Pubgrade, not yours. A Pubgrade
  of your own gets notifications only from the builds that you, or the
  maintainers of a product, set up to notify it (see [Get the sidecar
  subscribed](automatic-upgrades.md#get-the-sidecar-subscribed)).
- **Data nodes.** Requirements for DRS services are not written yet, and
  DRS-Filer has no release (see [DRS-Filer](services/drsfiler.md)).
- **Sensitive data.** Nothing here has been reviewed for personal or other
  sensitive data. If your federation needs that, plan its legal and
  technical safeguards first (see [Sensitive
  Data](../partners-and-developers/sensitive-data.md)).

## What's next

- [Services](services/index.md): what each product does, with its docs.
- [Policies and Requirements](policies.md): a set of rules to adapt.
- [GA4GH Standards](../partners-and-developers/ga4gh-standards.md): the APIs
  and their versions.
- Questions and experiences: the [Q&A forum][elixir-on-cloud-forum], or
  [cloud-service@elixir-europe.org][elixir-on-cloud-email]. If you run a
  federation with these products, you can add your deployment to the
  "Known deployments" table in the repository of each product (see
  [Packages](../partners-and-developers/packages.md#services-built-with-these-packages)).

[conquest]: <https://github.com/elixir-cloud-aai/conquest>
[conquest-federation]: <https://github.com/elixir-cloud-aai/conquest#federation-remote-tes-endpoints>
[cr-docs]: <https://cloud-registry.readthedocs.io/en/v1.0.0rc2/>
[foca-528]: <https://github.com/elixir-cloud-aai/foca/issues/528>
[krini]: <https://github.com/elixir-cloud-aai/krini>
[krini-login]: <https://krini.readthedocs.io/en/v0.1.0/operator-guide/login/>
[krini-operator-guide]: <https://krini.readthedocs.io/en/v0.1.0/operator-guide/>
[poiesis-federations]: <https://github.com/JaeAeich/poiesis/blob/c506d9d04510accfc218056d8185fdd18b046963/docs/app/docs/guides/oidc-federations.md>
[protes-501]: <https://github.com/elixir-cloud-aai/proTES/issues/501>
[protes-credentials]: <https://protes.readthedocs.io/en/v0.11.0/access-control/#credentials-of-tes-instances>
[protes-discovery]: <https://protes.readthedocs.io/en/v0.11.0/configuration/#discovery-in-a-service-registry>
[protes-docs]: <https://protes.readthedocs.io/en/v0.11.0/>
[protes-identity-tags]: <https://protes.readthedocs.io/en/v0.11.0/access-control/#user-identity-at-tes-instances>
[protes-pinning]: <https://protes.readthedocs.io/en/v0.11.0/plugins/#pinning-tasks-to-a-tes-instance>
[protes-service-clients]: <https://protes.readthedocs.io/en/v0.11.0/access-control/#service-clients>
[protes-roles]: <https://protes.readthedocs.io/en/v0.11.0/access-control/#roles>
[protes-task-tracking]: <https://protes.readthedocs.io/en/v0.11.0/operations/#task-tracking>
[protes-tes-instances]: <https://protes.readthedocs.io/en/v0.11.0/configuration/#tes-instances>
[prowes-130]: <https://github.com/elixir-cloud-aai/proWES/issues/130>
[tes-authz]: <https://github.com/elixir-cloud-aai/tes-authz>
[tes-authz-docs]: <https://tes-authz.readthedocs.io/en/latest/>
[tes-authz-spec]: <https://tes-authz.readthedocs.io/en/latest/specification/>
