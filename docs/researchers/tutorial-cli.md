---
last_verified: 2026-12-07
---

# Tutorial: Your First Run from the Command Line

## Synopsis

This tutorial takes you from installing `ga4gh-cli`, the command-line tool of
the [GA4GH SDK](https://github.com/ga4gh/ga4gh-sdk), to the results of your
first analysis on ELIXIR On-Cloud. You find services in the Cloud Registry,
log in with an LS Login token, and run two jobs:

- **Part 1:** a [GA4GH TES][ga4gh-tes] task that counts the lines, words
  and characters of a small text file.
- **Part 2:** a small [Snakemake](https://snakemake.github.io/) workflow,
  on the [GA4GH WES][ga4gh-wes] service Conquest, that writes a greeting in
  four languages into four files. Conquest sends the jobs of the workflow
  through the TES gateway of the deployment, proTES, to the TES services of
  the Nodes.

How long it takes depends mostly on how long the services need to run the
task and the workflow.

The tutorial uses a demo file of this documentation and the Snakemake
example that the web portal Krini offers, so that you can do the same in
your browser ([Tutorial: Your First Run in Krini](tutorial-krini.md)). Each
step does one thing and links to [Use the Command Line](cli.md), the reference of the
tool, which explains all commands and options; this page doesn't repeat it.
The commands are for Bash or Zsh on Linux or macOS.

The tutorial uses [release
0.1.0](https://github.com/ga4gh/ga4gh-sdk/releases/tag/v0.1.0) of the CLI.
The CLI sends an LS Login access token that you put into a variable; step 5
shows how to get one.

!!! warning "Synthetic or public data only"
    The deployment is a sandbox for demos and tests. The demo file is public;
    don't use the services with personal or other sensitive data.

## 1. Before you start

You need:

- **`curl`, `tar` and [`jq`](https://jqlang.org/),** to install the CLI
  and for the demo files and results, and `sha256sum` (on macOS: `shasum`)
  to check the download.
- **An LS Login account.** See the [LS Login and registration
  guide](https://www.lifescience-ri.eu/ls-login-and-registration-guide/).
- **Compute access,** that is, membership in the LS Login group
  `ECP_CLN:EOC-Compute` (see [Apply for compute
  access](index.md#apply-for-compute-access)).

The Cloud Registry lists the TES and WES services of the deployment (step
4), but a listed service doesn't always accept your token. The TES gateway
of the deployment, proTES, for part 1, and the WES service Conquest, for
part 2, accept the access tokens that members of `ECP_CLN:EOC-Compute`
copy from Krini (step 5). To ask for other services that you can use, write to
[cloud-service@elixir-europe.org][elixir-on-cloud-email] and say that you
want to follow this tutorial.

What you run:

| What | What it is |
|---|---|
| [`LICENSE`](https://raw.githubusercontent.com/elixir-cloud-aai/docs/main/LICENSE) of this documentation | The text file that the task of part 1 counts. |
| [nathanhaigh/snakemake-hello-world](https://github.com/nathanhaigh/snakemake-hello-world) | The Snakemake workflow of part 2, at a fixed commit: the example **Snakemake** of Krini's workflow form. |

## 2. Install the CLI

Download the CLI 0.1.0, check it and put it into `~/.local/bin` (see
[Install](cli.md#install), which also has the container image and the build
from source). Set `target` to the one of your computer:
`x86_64-unknown-linux-gnu` or `aarch64-unknown-linux-gnu` on Linux,
`x86_64-apple-darwin` on a Mac with an Intel processor, or
`aarch64-apple-darwin` on a Mac with Apple silicon.

```bash
version=0.1.0
target=x86_64-unknown-linux-gnu
archive="ga4gh-cli-$version-$target.tar.gz"
base="https://github.com/ga4gh/ga4gh-sdk/releases/download/v$version"
(
  cd "$(mktemp -d)" &&
  curl --fail --location --remote-name "$base/$archive" &&
  curl --fail --location --remote-name "$base/SHA256SUMS" &&
  grep " $archive\$" SHA256SUMS > archive.sha256 &&
  sha256sum --check archive.sha256 &&
  tar -xzf "$archive" &&
  mkdir -p ~/.local/bin &&
  mv "ga4gh-cli-$version-$target/ga4gh-cli" ~/.local/bin/ &&
  rm -r "$PWD"
)
```

The commands work in a new, empty folder, which they delete at the end, and
each runs only if the one before it succeeded. On macOS, write `shasum -a 256
--check` instead of `sha256sum --check`. The binaries aren't signed, so macOS
may block the CLI until you remove its quarantine attribute; check the build
provenance of the archive first, as [Download the
binary](cli.md#download-the-binary) describes.

**Check:** the checksum line ends with `OK`, and

```bash
ga4gh-cli --version
```

prints `ga4gh-cli 0.1.0`. If a download or the checksum fails, nothing is
installed: run the commands again. If the shell doesn't find
`ga4gh-cli`, add `~/.local/bin` to your `PATH`, for example with
`export PATH="$HOME/.local/bin:$PATH"`.

## 3. Point the CLI at the Cloud Registry

The CLI reads the addresses of the services from `~/.ga4gh-cli/config.json`.
Create it with the Cloud Registry of ELIXIR On-Cloud, which anyone can read
without a token. The command doesn't change a file that already exists; in
that case, add the `REGISTRY` section in a text editor (see
[Configure](cli.md#configure)).

```bash
mkdir -p ~/.ga4gh-cli
[ -e ~/.ga4gh-cli/config.json ] || printf '%s\n' '{
  "REGISTRY": {
    "base_path": "https://elixir-on.cloud/ga4gh/registry/v1"
  }
}' > ~/.ga4gh-cli/config.json
chmod 600 ~/.ga4gh-cli/config.json
```

## 4. Find your services

List the TES and the WES services in the Cloud Registry (see [Find services
in the Cloud Registry](cli.md#find-services-in-the-cloud-registry)):

```bash
ga4gh-cli registry list --type tes
ga4gh-cli registry list --type wes
```

**Check:** the TES list has the TES gateway of the deployment, proTES
([registry entry][registry-protes]), with the address of its TES API:

```text
ZNJ5SN  org.ga4gh:tes:1.1.0    <address of the TES API of proTES>
```

The WES list has the WES service Conquest, at the CZ Node ([registry
entry][registry-conquest]), with the address of its WES API:

```text
SUAP0W  org.ga4gh:wes:1.1.0  <address of the WES API of Conquest>
```

The lists also have the other TES and WES services, with their `URL`s. If a
service that you got access to isn't listed, use the address that its
operators gave you.

Read the API roots of proTES and Conquest from the registry's API (`GET
/services/<ID>`) into variables:

```bash
REGISTRY=https://elixir-on.cloud/ga4gh/registry/v1
TES=$(curl -fsS "$REGISTRY/services/ZNJ5SN" | jq -r .url)
WES=$(curl -fsS "$REGISTRY/services/SUAP0W" | jq -r .url)
printf '%s\n' "$TES" "$WES"
case "$TES" in https://*) ;; *) echo 'TES: no HTTPS address, stop here'; TES= ;; esac
case "$WES" in https://*) ;; *) echo 'WES: no HTTPS address, stop here'; WES= ;; esac
```

`printf` prints the two API roots, one per line. If a line is empty,
`curl` couldn't read the registry, and the `case` line of that variable
says `no HTTPS address`: run the commands again. The variables last until
you close the terminal; in a new one, run the first six lines again.

!!! warning "Check the addresses before you send your token"
    From step 5 on, the CLI sends your token to the addresses in `TES` and
    `WES`. Before you go on, check that `printf` printed two `https://`
    addresses, the same that the registry's web interface shows for
    [proTES][registry-protes] and [Conquest][registry-conquest]. If
    `printf` printed an address that doesn't start with `https://` (a
    command then says `no HTTPS address, stop here`), or if an address
    looks unexpected, stop and tell us (see the end of this page): the
    commands above empty the variable of an address that doesn't start
    with `https://`, so that no token goes to it.

!!! warning "Send your token only to services that you trust"
    The CLI sends your token to every service that you configure with it,
    and anyone who runs that service can act as you until the token
    expires. The CLI doesn't show whether a service is verified. For other
    services than proTES and Conquest, use only those that you got access
    to, check that their addresses match the ones that their operators gave
    you, and check them in the [front end of the Cloud
    Registry][elixir-cloud-registry]: on the safe side, use only services
    that are both verified and synced (see [Using the Cloud
    Registry](../operators/using-cloud-registry.md#looking-up-services)). A
    label in the registry doesn't replace your own check.

Then add a `TES` and a `WES` section to `~/.ga4gh-cli/config.json`, with
proTES as the TES service and Conquest as the WES service, at the API roots
in `$TES` and `$WES` (see [Configure](cli.md#configure)). The command adds
only sections that the file doesn't have yet, and keeps those that it has.
It changes nothing if the file uses profiles (see [Use several deployments
with profiles](cli.md#use-several-deployments-with-profiles)) or isn't
valid JSON, and then says so:

```bash
(umask 077 && jq --arg tes "${TES:?read the addresses first}" --arg wes "${WES:?read the addresses first}" '
  if has("profiles") then error("the file uses profiles: add the sections in a text editor") else
  .TES //= {base_path: $tes, oauth_access_token_env: "LS_LOGIN_TOKEN"} |
  .WES //= {base_path: $wes, oauth_access_token_env: "LS_LOGIN_TOKEN"} end
' ~/.ga4gh-cli/config.json > ~/.ga4gh-cli/config.json.new) &&
  cat ~/.ga4gh-cli/config.json.new >| ~/.ga4gh-cli/config.json
rm -f ~/.ga4gh-cli/config.json.new
chmod 600 ~/.ga4gh-cli/config.json
```

If the file had a `TES` or a `WES` section already, or uses profiles, set
the `base_path` of the TES and the WES service in a text editor to the
addresses that `printf '%s\n' "$TES" "$WES"` prints. For
another service, `base_path` is the root of its API: copy the `URL` from
the list as it is, and add the path of the API only if the `URL` ends
before it, for example, `/ga4gh/tes/v1` for a TES service. Your file then
looks like this:

```json
{
  "REGISTRY": {
    "base_path": "https://elixir-on.cloud/ga4gh/registry/v1"
  },
  "TES": {
    "base_path": "<address of the TES API of proTES>",
    "oauth_access_token_env": "LS_LOGIN_TOKEN"
  },
  "WES": {
    "base_path": "<address of the WES API of Conquest>",
    "oauth_access_token_env": "LS_LOGIN_TOKEN"
  }
}
```

The file keeps the addresses of the day you create it: if a service moves,
its registry entry shows the new address, and you change `base_path` in
the file.

`oauth_access_token_env` tells the CLI to send the token in the variable
`LS_LOGIN_TOKEN`. Leave it out for a service that doesn't need a token.

## 5. Log in

The CLI sends a token that you put into a variable. Get an LS Login access
token in one of these ways, and ask the operators of your services which of
them they accept:

- **With your own LS Login client,** as [Get an access
  token](../partners-and-developers/apis.md#2-get-an-access-token)
  describes.
- **From Krini,** the web portal: log in, then copy your token, as [Copy your
  access token](krini.md#copy-your-access-token) describes.

Put the token into the variable in the terminal where you use the CLI (see
[Log in with LS Login](cli.md#log-in-with-ls-login)). The token isn't shown
and isn't saved in the history of the shell:

```bash
read -rs LS_LOGIN_TOKEN   # paste the token, then press Enter
export LS_LOGIN_TOKEN
```

**Check:** both services answer:

```bash
ga4gh-cli tes list
ga4gh-cli wes list
```

The commands list your tasks and runs, or none. `401 Unauthorized` means
that the token expired or that the service doesn't accept it: get a new one,
or ask the operators. `403 Forbidden` means that your account isn't a member
of `ECP_CLN:EOC-Compute` yet, or that your token is older than your
membership: get a new one.

## Part 1: Run a task

A TES task runs a command in a container. Here, the command is `wc`, and the
service copies the text file into the container before the command starts.

### 6. Create the task

Create an empty folder for the demo files, so that they don't overwrite
files of yours, and work in it until the end of the tutorial:

```bash
mkdir ga4gh-cli-tutorial
cd ga4gh-cli-tutorial
```

`mkdir` stops with `File exists` if the folder is already there: then
choose another name.

Write the task into a file and send it (see [Create a
task](cli.md#create-a-task)):

```bash
printf '%s\n' '{
  "name": "count-words",
  "inputs": [
    {
      "url": "https://raw.githubusercontent.com/elixir-cloud-aai/docs/main/LICENSE",
      "path": "/data/LICENSE",
      "type": "FILE"
    }
  ],
  "executors": [
    {
      "image": "alpine:3.20",
      "command": ["wc", "/data/LICENSE"]
    }
  ]
}' > count-words-task.json
TASK_ID=$(ga4gh-cli tes create count-words-task.json)
echo "${TASK_ID:?no task ID, see Check for errors}"
```

**Check:** the CLI prints the ID of the new task. If it ends with an error
(and `echo` says `no task ID`),
see [Check for errors](cli.md#check-for-errors) before you send the task
again.

### 7. Follow the task

Ask for its state until it is `COMPLETE` (see [Get the state of a
task](cli.md#get-the-state-of-a-task)). Tasks first wait in `QUEUED` until
the service has resources; this can take a few minutes.

```bash
ga4gh-cli tes status "$TASK_ID"
```

If the state is `EXECUTOR_ERROR` or `SYSTEM_ERROR`, read the logs as in the
next step. Not every TES service can fetch files from an `https` address: if
the input is the problem, remove `inputs` from the task and use the command
`["echo", "Hello"]` instead, which checks everything else.

### 8. Read the result

Get the task with its logs, and pick the standard output of its command (see
[Get a task](cli.md#get-a-task)):

```bash
ga4gh-cli tes get "$TASK_ID" FULL | jq -r '.logs[-1].logs[0].stdout'
```

**Result:** the numbers of lines, words and characters of the file:

```text
      121      1066      7048 /data/LICENSE
```

The numbers change if the file changes. Some services return no standard
output in the logs; then the result is `null`.

## Part 2: Run a workflow

A WES service runs a whole workflow. Here, the service is Conquest, at the
CZ Node, and the workflow is
[nathanhaigh/snakemake-hello-world](https://github.com/nathanhaigh/snakemake-hello-world),
in Snakemake: it writes `Bonjour, World!`, `Ciao, World!`, `Hello, World!`
and `Hola, World!` into four files, one job per file. Conquest sends the
four jobs through proTES to the TES services of the Nodes.

### 9. Start the workflow

Start a run with the address of the workflow, its language and version,
and the workflow engine (see [Start a run](cli.md#start-a-run)). Conquest
runs workflows from public GitHub repositories, at a full commit, which
you pass as the engine parameter `revision`. The workflow has no inputs, so
its parameters are empty:

```bash
RUN_ID=$(ga4gh-cli wes run https://github.com/nathanhaigh/snakemake-hello-world \
  --type SMK --type_version 9.17.3 \
  --engine snakemake --engine_version 9.17.3 \
  --engine_parameter revision=225cc26bdb097d8deb060306e64c24adbc8ccffc \
  --params '{}')
echo "${RUN_ID:?no run ID, see Check for errors}"
```

These are the values of the example **Snakemake** in Krini.

**Check:** the CLI prints the ID of the new run. Conquest may take a
moment to answer. If the CLI ends with an error, see [Check for
errors](cli.md#check-for-errors) before you start the run again.

### 10. Follow the run

Ask for its state until it is `COMPLETE` (see [Follow a
run](cli.md#follow-a-run)). This usually takes a few minutes, and longer
if the TES services are busy:

```bash
ga4gh-cli wes status "$RUN_ID"
```

The four jobs of the workflow belong to Conquest, which sent them to
proTES, not to you: `ga4gh-cli tes list` doesn't show them. You follow
them in the run.

### 11. Read the result

Get the run, and pick its outputs:

```bash
ga4gh-cli wes get "$RUN_ID" | jq '.outputs'
```

**Result:** `outputs` lists the four files, each with an `https` address
of Conquest:

```json
{
  "Bonjour/world.txt": "<WES API>/runs/<run ID>/files/outputs/Bonjour/world.txt",
  "Ciao/world.txt": "<WES API>/runs/<run ID>/files/outputs/Ciao/world.txt",
  "Hello/world.txt": "<WES API>/runs/<run ID>/files/outputs/Hello/world.txt",
  "Hola/world.txt": "<WES API>/runs/<run ID>/files/outputs/Hola/world.txt"
}
```

`<WES API>` stands for the API root of Conquest, which you read from the
registry in step 4.

Conquest serves these files to you only, with your token. To read a small
file, ask for it with `inline=1`, and send your token in a header that a
small function writes, so that the token doesn't show in the list of
processes of your computer:

```bash
auth() { printf 'Authorization: Bearer %s\n' "$LS_LOGIN_TOKEN"; }
ADDRESS=$(ga4gh-cli wes get "$RUN_ID" | jq -r '.outputs["Hello/world.txt"]')
curl -fsS -H @<(auth) "$ADDRESS?inline=1"
```

**Result:**

```text
Hello, World!
```

`curl -f` stops with an error if Conquest refuses your token (`401`) or
the run has no such file (`404`). Conquest keeps the files of a run for a
limited time only, and deletes them afterwards.

If the run failed, `jq '.run_log'` instead of `jq '.outputs'` shows the
log of the workflow engine: its `stdout` is an `https` address of Conquest,
which you read as above, with `inline=1` and your token.

## 12. Clean up

Remove the token from the terminal, and the demo files and their folder:

```bash
unset LS_LOGIN_TOKEN
unset -f auth
rm count-words-task.json
cd ..
rmdir ga4gh-cli-tutorial
```

`rmdir` removes only an empty folder, so it keeps any other file that you
saved there.

The configuration file holds no token, so you can keep it for next time.

## Where to go next

- All commands and options, for example, to find workflows in WorkflowHub or to
  attach files to a run: [Use the Command Line](cli.md).
- More workflows on Conquest, in Nextflow and WDL, and tasks at every
  Node: [Tutorial: End to End Across Nodes](tutorial-end-to-end.md).
- Do the same in your browser: [Tutorial: Your First Run in
  Krini](tutorial-krini.md).
- Run a workflow on the TES services of several Nodes: [Run Workflows
  Across Nodes](federated-workflows.md).

## How this tutorial was tested

The maintainer of ELIXIR On-Cloud walked this tutorial against the live
services on 2 December 2026
([docs#112](https://github.com/elixir-cloud-aai/docs/issues/112)). Part 2
was rewritten on 7 December 2026 for the Snakemake example on Conquest,
instead of a CWL workflow that no WES service of the deployment runs
([docs#269](https://github.com/elixir-cloud-aai/docs/issues/269)). Its
command follows the check of Conquest's examples, in which the same
workflow ran `COMPLETE` on Conquest through proTES on 4 December 2026, and
its result follows the workflow and Conquest's documentation; the
rewritten part 2 hasn't been walked as written yet. The commands and
options of the CLI follow [Use the Command Line](cli.md), which was tested
with release 0.1.0 of the SDK. The commands of step 4 that read the
addresses of proTES and Conquest from the registry and add them to the
configuration file ran on 25 December 2026. If you follow this tutorial,
please tell us what didn't work: in the
[Discussions][elixir-on-cloud-forum] or in an issue in the [docs
repository](https://github.com/elixir-cloud-aai/docs/issues).

[registry-conquest]: <https://registry.elixir-on.cloud/dashboard/services/view/SUAP0W>
[registry-protes]: <https://registry.elixir-on.cloud/dashboard/services/view/ZNJ5SN>
