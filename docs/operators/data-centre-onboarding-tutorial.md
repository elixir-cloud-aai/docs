---
last_verified: null
---

# Tutorial: Onboard a Data Centre

## Synopsis

This tutorial is for the operators of data centres: sites that offer
storage, tools or workflows to the ELIXIR On-Cloud, but don't run tasks. It
takes such a site from a Kubernetes cluster to a [GA4GH TRS][ga4gh-trs]
service that is registered in the [Cloud Registry][elixir-cloud-registry]
and verified by its admins, and shows how to offer storage to the TES
services of the federation. To run tasks too, follow [Tutorial: Onboard a
Node](node-onboarding-tutorial.md).

What a data centre can offer today, and what is planned:

| Offer | Product | Status |
|---|---|---|
| Storage for the inputs and outputs of tasks | an S3 or FTP server, for example, [MinIO][minio] or [vsftpd][vsftpd] | available: see [step 2](#2-offer-storage-for-tasks) |
| Tools and workflows, through the TRS API | [TRS-Filer](services/trsfiler.md) 0.6.0 | available; writes need LS Login access tokens: see [step 3](#3-deploy-trs-filer) |
| Data objects, through the [DRS API][ga4gh-drs] | [DRS-Filer](services/drsfiler.md) | being revived, no release yet: not covered here yet |

The commands and values on this page come from the docs of each product,
at the versions in the table below. For anything else, follow the linked
product docs: they are the reference, and this page doesn't repeat them.
Nothing on this page depends on a particular Kubernetes distribution or
hosting provider.

| Product | Version | Role |
|---|---|---|
| [TRS-Filer][trsfiler-docs] (Helm chart) | 0.6.0 (TRS 2.0.2) | TRS service, with a MongoDB database |
| [Cloud Registry][cr-docs] | 1.0.0rc2 | Registry of the services |

!!! warning "Requirements for data nodes"
    Data nodes may join the federation (see [Who can
    join](index.md#who-can-join)). The requirements for every service of
    the federation are in [Policies and Requirements](policies.md);
    requirements specific to data nodes are not written down yet. What the
    admins check before they verify a service is in [What the admins
    check](using-cloud-registry.md#what-the-admins-check). Write to
    [cloud-service@elixir-europe.org][elixir-on-cloud-email] before you
    start. A reader who didn't write the steps below ran step 3 with
    TRS-Filer 0.6.0 on a local test cluster, with ingress-nginx, without
    TLS certificates and without tokens (writes without a token get `401
    Unauthorized`). Writes with LS Login tokens and the steps that need
    the registry or the admins haven't been tested that way yet: please
    report what doesn't work.

## 1. Prerequisites

You need:

- **A cluster.** A Kubernetes or OpenShift cluster, a namespace of your
  own for TRS-Filer, for example, `trs`, and the right to create the chart's
  objects in it: Deployments, Services, ConfigMaps, Secrets,
  PersistentVolumeClaims, NetworkPolicies, PodDisruptionBudgets (with
  more than one replica), and Ingresses, Gateway API HTTPRoutes or
  OpenShift Routes (see [Names and labels][trsfiler-names]).
- **Tools:** `kubectl`, [Helm](https://helm.sh/) 3, `openssl` (for the
  passwords below), `curl`, and, to check the
  chart before you install it, the [GitHub CLI](https://cli.github.com/) and
  [cosign](https://docs.sigstore.dev/cosign/system_config/installation/) 3
  or later.
- **Storage.** A default storage class that applies `fsGroup`, as most
  dynamically provisioned volumes do: MongoDB keeps its data in a
  persistent volume claim (1 GiB by default, see
  [Persistence][trsfiler-persistence] and [Security
  context][trsfiler-security-context]).
- **Ingress and HTTPS.** An Ingress controller (or a Gateway of the
  Gateway API, or OpenShift Routes), a host name that points to it, for
  example, `trs.example.org`, and a TLS certificate, for example, from
  Let's Encrypt with cert-manager. The Cloud Registry of this deployment
  accepts `https` URLs only, TRS-Filer advertises `https://<host name>` in
  its responses, and clients send their tokens with writes.
- **LS Login.** An [LS Login](ls-login.md) account, to log in to the Cloud
  Registry, and for your TRS-Filer:
    - the client ID of each app through which users get the tokens that
      they send to your TRS-Filer, for example, a front end of your own, or
      a client for scripts (see [Register your
      service](ls-login.md#register-your-service));
    - an LS Login group whose members are the admins of your TRS-Filer:
      they can change all tools and tool classes (see
      [Admins][trsfiler-admins]); the clients above must be allowed the
      scope `eduperson_entitlement`, so that LS Login releases the group
      to them (see [Groups and facilities](ls-login.md#groups-and-facilities)).

## 2. Offer storage for tasks

The TES services of the federation read the inputs of tasks from, and write
their outputs to, S3 or FTP servers. To offer storage:

1. Deploy an S3 or FTP server, as described in [Deploy
   storage](onboarding.md#2-deploy-storage): MinIO for S3, vsftpd for FTP,
   with TLS.
2. Write to [cloud-service@elixir-europe.org][elixir-on-cloud-email]: say
   which TES services may use it, and agree how their operators get the
   credentials. Never send credentials by plain email.
3. The operators of those TES services configure them with your server and
   credentials, for example, the `storage` value of the [TESK chart][tesk-storage].

!!! note "Storage servers and the registry"
    Storage servers aren't registered in the Cloud Registry: there is no
    GA4GH API type for them yet. Which storage servers the TES services of
    the federation use is agreed with the admins.

## 3. Deploy TRS-Filer

[TRS-Filer](services/trsfiler.md) serves tools and workflows through the
TRS API. Its [deployment guide][trsfiler-deployment] covers the installation
in full; this is the path for a data centre of the federation. Reads are
public; registering, changing and deleting tools need an access token of
LS Login (see [Access control][trsfiler-access-control]).

### Create the namespace and the database credentials

MongoDB requires credentials, which the chart reads from a Secret that you
create first (see [Authentication][trsfiler-mongodb-auth]), for example, with
random passwords:

```bash
kubectl create namespace trs
kubectl create secret generic trs-filer-mongodb-credentials -n trs \
    --from-literal=root-username=root \
    --from-literal=root-password="$(openssl rand -hex 24)" \
    --from-literal=username=trs-filer \
    --from-literal=password="$(openssl rand -hex 24)"
```

### Download and check the chart

Download the chart attached to the release, and check that TRS-Filer's
release workflow built and signed it from the release tag (see [Verifying
images and charts][trsfiler-verifying]). The chart includes FOCA's library
chart, which it is built on, and deploys the image of the release:

```bash
set -e  # stop if a check fails (Bash; in Fish, run the commands one by one)
gh release download v0.6.0 --repo elixir-cloud-aai/trs-filer \
    --pattern 'trs-filer-0.6.0.tgz*'
gh attestation verify trs-filer-0.6.0.tgz \
    --repo elixir-cloud-aai/trs-filer \
    --signer-workflow elixir-cloud-aai/trs-filer/.github/workflows/release.yml \
    --source-ref refs/tags/v0.6.0
cosign verify-blob trs-filer-0.6.0.tgz \
    --bundle trs-filer-0.6.0.tgz.sigstore.json \
    --certificate-oidc-issuer https://token.actions.githubusercontent.com \
    --certificate-identity https://github.com/elixir-cloud-aai/trs-filer/.github/workflows/release.yml@refs/tags/v0.6.0
```

### Write the values

Write your values into `my-values.yaml`: your host name, the Secret of
MongoDB, the identity provider and the admins (`config.security`), and the
service info (`config.service_info`). `config` holds settings of the app,
which the chart passes to it (see [Configuration][trsfiler-configuration]).
The chart refuses to render without the identity provider and an admin
group. Install first without exposing the API, and check it, before you
expose it:

```yaml
hostName: trs.example.org
mongodb:
  auth:
    existingSecret: trs-filer-mongodb-credentials
trsFiler:
  ingress:
    enabled: false
  route:
    enabled: false
config:
  security:
    auth:
      # LS Login, exactly as in the iss of its tokens (with the trailing /)
      issuers: ["https://login.aai.lifescience-ri.eu/oidc/"]
      # The LS Login client IDs of the apps that send tokens to TRS-Filer
      audience:
        - "<client ID of your front end>"
      # LS Login releases groups in the user info only
      userinfo_claims: ["eduperson_entitlement"]
    access_control:
      claim_groups: eduperson_entitlement
      group_mapping:
        # The LS Login group of your admins (quoted, as it contains #)
        "urn:geant:lifescience-ri.eu:group:<your admin group>#aai.lifescience-ri.eu": admin
  service_info:
    service:
      id: org.example.trs
      name: Example TRS
      description: Tools and workflows of Example
      organization:
        name: Example
        url: https://example.org/
      contactUrl: mailto:trs@example.org
      documentationUrl: https://example.org/trs/
      environment: prod
```

- **Audience:** LS Login puts the ID of the client that got a token into
  its `aud`. TRS-Filer accepts only tokens for the client IDs in
  `audience`: list every app through which users write, or their writes
  get `401 Unauthorized`. LS Login access tokens are JWTs as TRS-Filer
  requires them (`typ: at+jwt`, see [Authentication][trsfiler-authentication]).
- **Who may write:** every user with a valid token for one of these
  clients can register tools, and owns them: owners change their tools,
  and grant the roles `owner` and `maintainer` to other users and to
  their own groups (see [Roles on tools][trsfiler-roles]). Admins can do
  everything. To restrict writes further, for example, to trusted
  networks, use the means of your Ingress controller or Gateway (see
  [Exposing the app][trsfiler-exposing]).
- **Admins:** the value of your group in `eduperson_entitlement`, as LS
  Login releases it at its user info endpoint (see [Reading the
  entitlement values](ls-login.md#reading-the-entitlement-values)).
  Users are identified by issuer and subject (`<issuer>|<sub>`, see [User
  identifiers][trsfiler-user-identifiers]). `namespace: ""` for the
  issuer, which keeps subjects bare, is only for deployments with roles
  stored by earlier images: don't set it in a new deployment.
- **Tool classes:** by default, every user can add tool classes. To let
  only admins add them, or approve them, set
  `config.custom.access_control.tool_classes` (see [Adding tool
  classes][trsfiler-tool-classes]).
- **Service info:** the registry imports it in [step
  4](#4-register-the-service), and keeps the entry in sync with it, so set
  it before you install: at least `id` (unique, in reverse domain
  notation), `name`, `organization`, `contactUrl` and `environment`
  (`prod` or `test`; TRS-Filer's default, `dev`, is refused here). Follow
  the checklist of [Prepare Your Service
  Info](service-info.md#checklist). Without it, TRS-Filer serves the
  placeholders of its base config (`id: org.example.trs-filer`).

### Install TRS-Filer

Install the chart into the namespace, and check it from your machine:

```bash
helm upgrade --install trs-filer trs-filer-0.6.0.tgz -n trs -f my-values.yaml
kubectl rollout status deploy/trs-filer -n trs
kubectl get pods -n trs
kubectl port-forward -n trs service/trs-filer 8080:8080 &
sleep 2
curl http://localhost:8080/ga4gh/trs/v2/service-info
curl -s -o /dev/null -w '%{http_code}\n' -X POST \
    http://localhost:8080/ga4gh/trs/v2/tools \
    -H 'Content-Type: application/json' -d '{}'
kill %1  # stop the port forward
```

The pods of TRS-Filer and MongoDB should be running (the app may restart
once while MongoDB starts), the service info should show your values, with
the type `org.ga4gh` / `trs` / `2.0.2`, and the write without a token must
print `401`. If the app doesn't start, its log names the setting that is
missing (`kubectl logs deploy/trs-filer -n trs`). If local port 8080 is
taken, the port forward fails, and `curl` reaches whatever listens there:
use another local port, for example, `18080:8080` and
`http://localhost:18080`.

### Expose the API

Enable the Ingress in `my-values.yaml`, for example, with a certificate of
cert-manager:

```yaml
trsFiler:
  ingress:
    enabled: true
    className: nginx
    https:
      enabled: true
      # The name of your ClusterIssuer
      issuer: letsencrypt-prod
```

On OpenShift, keep the Ingress disabled and enable the Route instead
(`trsFiler.route.enabled: true`); with the Gateway API, use
`trsFiler.httpRoute` (see [Exposing the app][trsfiler-exposing]). The
chart routes all paths to the app, also FOCA's permissions API under
`/admin/`, which only admins can use: to keep it off the internet, block
`/admin/` at your proxy (see [Exposing the app][trsfiler-exposing]).
Behind a proxy that terminates TLS, the links of tool listings get `http`
unless the app trusts the proxy's forwarded headers (see [Forwarded
headers][trsfiler-forwarded-headers]).

Then upgrade the release, and check from outside that the service info is
public and writes without a token are refused:

```bash
helm upgrade --install trs-filer trs-filer-0.6.0.tgz -n trs -f my-values.yaml
curl https://trs.example.org/ga4gh/trs/v2/service-info
curl -s -o /dev/null -w '%{http_code}\n' -X POST \
    https://trs.example.org/ga4gh/trs/v2/tools \
    -H 'Content-Type: application/json' -d '{}'
```

The second request must print `401`.

!!! note "Upgrading from TRS-Filer 0.5.0"
    Releases of the chart of 0.5.0 can't be upgraded: uninstall them and
    install the chart of 0.6.0, moving the database, as described in [From
    earlier charts][trsfiler-from-earlier-charts]. Convert your values
    (for example, `host_name` is now `hostName`, `trs_filer` is
    `trsFiler`), and replace a config overlay of your own for the service
    info with `config.service_info`. Read the [upgrade
    steps][trsfiler-upgrading-050] first. Tools stored by 0.5.0 have no
    owners: only admins can change them, until an admin grants them owners
    (see [Roles on tools][trsfiler-roles]). The restriction of writes at
    your Ingress controller or proxy is no longer needed, as TRS-Filer
    requires tokens itself; keep it if you want writes from trusted
    networks only.

## 4. Register the service

Register your TRS service in the [Cloud Registry][elixir-cloud-registry] by
importing its service info, and keep sync on, as for a TES service (see
[step 5 of the Node tutorial](node-onboarding-tutorial.md#5-register-the-service)
and [Using the Cloud
Registry](using-cloud-registry.md#registering-a-service)). In short:

1. Check your service info against the rules of this deployment, as
   described in [Check before you
   import](service-info.md#check-before-you-import).
2. Log in to the [Cloud Registry][elixir-cloud-registry] with LS Login.
3. Import `https://trs.example.org/ga4gh/trs/v2/service-info`, check the
   values, and register them, with **Keep this service in sync with its
   service info** ticked.
4. If the registry answers that the API type or its version isn't allowed,
   ask the [admins][elixir-on-cloud-email] to add the TRS type (TRS-Filer
   0.6.0 reports `org.ga4gh` / `trs` / `2.0.2`): only they can add types in
   this deployment.

## 5. Get verified

Write to [cloud-service@elixir-europe.org][elixir-on-cloud-email] with the
address of your entry, and ask for its verification, as described in [step
6 of the Node tutorial](node-onboarding-tutorial.md#6-get-verified).

The admins check a TRS entry as any other entry, see [What the admins
check](using-cloud-registry.md#what-the-admins-check).

## 6. Add tools and workflows

Register your tools and workflows with an LS Login access token of a
client in your `audience`, as described in [Registering
tools][trsfiler-registering-tools] and [Access
control][trsfiler-access-control] in the TRS-Filer docs. Researchers then
find them through the TRS API of your service.

## 7. Keep the registry entry up to date

End every upgrade, move or change of TRS-Filer, for example, with `helm upgrade`,
with this step: **update the service's Cloud Registry entry, or check that
sync did.** With sync on, check that the entry shows the new version,
labelled `synced`; after a new URL or API type, ask the
[admins][elixir-on-cloud-email] to verify it again. See [After a deployment
or an upgrade](using-cloud-registry.md#after-a-deployment-or-an-upgrade).
Upgrade with your values file, not with `helm upgrade --reuse-values` (see
[Upgrades][trsfiler-upgrades]).

[cr-docs]: <https://cloud-registry.readthedocs.io/en/v1.0.0rc2/>
[tesk-storage]: <https://tesk.readthedocs.io/en/latest/deployment/#storage-backends>
[trsfiler-access-control]: <https://trs-filer.readthedocs.io/en/v0.6.0/access-control/>
[trsfiler-admins]: <https://trs-filer.readthedocs.io/en/v0.6.0/access-control/#admins>
[trsfiler-authentication]: <https://trs-filer.readthedocs.io/en/v0.6.0/access-control/#authentication>
[trsfiler-configuration]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#configuration>
[trsfiler-deployment]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/>
[trsfiler-docs]: <https://trs-filer.readthedocs.io/en/v0.6.0/>
[trsfiler-exposing]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#exposing-the-app>
[trsfiler-forwarded-headers]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#forwarded-headers>
[trsfiler-from-earlier-charts]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#from-earlier-charts>
[trsfiler-mongodb-auth]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#authentication>
[trsfiler-names]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#names-and-labels>
[trsfiler-persistence]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#persistence>
[trsfiler-registering-tools]: <https://trs-filer.readthedocs.io/en/v0.6.0/api/#registering-tools>
[trsfiler-roles]: <https://trs-filer.readthedocs.io/en/v0.6.0/access-control/#roles-on-tools>
[trsfiler-security-context]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#security-context>
[trsfiler-tool-classes]: <https://trs-filer.readthedocs.io/en/v0.6.0/configuration/#adding-tool-classes>
[trsfiler-upgrades]: <https://trs-filer.readthedocs.io/en/v0.6.0/deployment/#upgrades>
[trsfiler-upgrading-050]: <https://trs-filer.readthedocs.io/en/v0.6.0/upgrading/#from-050>
[trsfiler-user-identifiers]: <https://trs-filer.readthedocs.io/en/v0.6.0/configuration/#user-identifiers>
[trsfiler-verifying]: <https://trs-filer.readthedocs.io/en/v0.6.0/operations/#verifying-images-and-charts>
