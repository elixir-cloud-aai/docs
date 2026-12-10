---
last_verified: null
---

# Tutorial: Run a Task on the NL Node (TESP)

## Synopsis

This tutorial shows you how to run a [GA4GH TES][ga4gh-tes] task on
**TESP on SURF Research Cloud**, the TES service of the NL Node at SURF.
You run the same small task twice:

- **Part 1:** in your browser, with [Krini](krini.md), the web portal of
  ELIXIR On-Cloud.
- **Part 2:** from your terminal, with `ga4gh-cli`.

The task counts the lines, words and characters of a small text file. It
takes about 20 minutes. For part 1 you need only a web browser.

!!! warning "Every user can see and cancel your tasks"
    TESP doesn't keep an owner per task yet. Every user who gets in can
    list, read and cancel all tasks of the service, including yours, and
    tasks running at the same time share one user on the machine. Use only
    public or synthetic data: never personal or other sensitive data, and
    never a password, token or key in a task.

!!! note "How TESP differs from the other TES services"
    - **You call it directly.** TESP isn't behind the TES gateway of the
      deployment, proTES. Choose it in Krini, or send your requests to its
      own address.
    - **Its address is already the API root:**
      `https://surfendpoint.srcdevops.src.surf-hosted.nl/tes/v1`. Don't
      add `/ga4gh/tes/v1` to it, as you do for other services.
    - **It runs on one virtual machine.** Each task runs in an Apptainer
      container, as a Slurm job. Keep tasks small.
    - **It is a test service.** Its registry entry says `test`.
    - **It isn't verified in the Cloud Registry.** Only the services behind
      proTES are verified. Its operator is SURF (see its [registry
      entry][tesp-registry-entry]). You decide whether you send your token
      to it (see [Which TES services you can
      use](index.md#which-tes-services-you-can-use)).

## 1. Before you start

You need:

- **An LS Login account,** and **compute access**: membership in the LS
  Login group `ECP_CLN:EOC-Compute`. See [Before you
  start](krini.md#before-you-start) in the Krini user guide.
- **For part 2:** a Linux or macOS terminal with `curl`, `tar`, `jq` and
  `sha256sum` (`shasum -a 256` on macOS).

TESP accepts only access tokens that LS Login issued to Krini. In part 2,
you copy such a token from Krini; tokens of other clients get `401`.

What you run:

| What | What it is |
|---|---|
| [`LICENSE`](https://raw.githubusercontent.com/elixir-cloud-aai/docs/main/LICENSE) of this documentation | The text file that the task counts. TESP fetches it from its `https` address. |
| `alpine:3.20` | The container image. TESP pulls it from Docker Hub and runs it with Apptainer. |

## Part 1: Run the task in Krini

### 2. Log in

1. Open <https://portal.elixir-on.cloud> in your browser.
2. Log in with LS Login, as [Log in](krini.md#log-in) describes.

**Check:** the sidebar menu shows **User Tier : Compute** (or **Admin**).
With **User**, you can't run the task yet (see [Access
tiers](krini.md#access-tiers)).

### 3. Choose TESP

1. Open **Tasks** in the sidebar.
2. In **Select TES Instance**, choose **TESP on SURF Research Cloud**.

**Check:** the list below shows the tasks on TESP, or none. Because of the
shared owner, it may show other users' tasks too.

### 4. Create the task

1. Select **Create Task**.
2. Fill in these values, and leave the other fields empty:

    | Field | Value |
    |---|---|
    | **Name** | `count-words` |
    | **Executors** › **Image** | `alpine:3.20` |
    | **Executors** › **Command** | `wc` on the first line, `/data/LICENSE` on the second |
    | **Inputs** › **URL** | `https://raw.githubusercontent.com/elixir-cloud-aai/docs/main/LICENSE` |
    | **Inputs** › **Path in container** | `/data/LICENSE` |
    | **Inputs** › type | `FILE` |

    **Inputs** is under **Inputs, outputs, resources and metadata**.

3. Select **Submit Task**.

**Check:** Krini shows "Task submitted successfully!" and the ID of the
task. Note it; on TESP, the ID tells your task apart from other users'.

### 5. Read the result

1. Open **Tasks** again, and find your task by its ID.
2. Wait until its state is `COMPLETE`. The first task on TESP after a while
   takes a few minutes longer, as TESP pulls and converts the image.
3. Select **View Details** and read the standard output in the logs.

**Result:**

```text
      121      1066      7048 /data/LICENSE
```

The numbers change if the file changes. If the state is `SYSTEM_ERROR` or
`EXECUTOR_ERROR`, see [Troubleshooting](#troubleshooting).

## Part 2: Run the task from your terminal

### 6. Install `ga4gh-cli`

Download the release into a new folder, check it, and unpack it. Use the
target of your computer: `x86_64-unknown-linux-gnu`, `aarch64-apple-darwin`
or another one from the [release page][cli-release].

```bash
mkdir -p ~/tesp-tutorial && cd ~/tesp-tutorial
version=0.1.0
target=x86_64-unknown-linux-gnu
archive="ga4gh-cli-$version-$target.tar.gz"
base="https://github.com/ga4gh/ga4gh-sdk/releases/download/v$version"
curl -fLO "$base/$archive"
curl -fLO "$base/SHA256SUMS"
grep " $archive\$" SHA256SUMS | sha256sum --check
tar -xzf "$archive"
cp "ga4gh-cli-$version-$target/ga4gh-cli" .
./ga4gh-cli --version
```

**Check:** `sha256sum` prints `OK`, and the last command prints the
version. For more ways to install it, see [Use the Command
Line](cli.md).

### 7. Point it at TESP

`ga4gh-cli` reads its services from `~/.ga4gh-cli/config.json`. Set the TES
service to the address of TESP, as it is, and tell the CLI to take the
token from the variable `TOKEN`:

```bash
mkdir -p ~/.ga4gh-cli
cat > ~/.ga4gh-cli/config.json <<'EOF'
{
  "TES": {
    "base_path": "https://surfendpoint.srcdevops.src.surf-hosted.nl/tes/v1",
    "oauth_access_token_env": "TOKEN"
  }
}
EOF
./ga4gh-cli service-info --service TES | jq '{name, organization: .organization.name, environment}'
```

If you already have a `config.json`, keep a copy first, and change only
its `TES` part.

**Check:** the last command needs no token, and prints:

```json
{
  "name": "TESP on SURF Research Cloud",
  "organization": "SURF",
  "environment": "test"
}
```

### 8. Get a token

TESP isn't verified in the Cloud Registry: only the services behind proTES
are. Its operator is SURF (see its [registry
entry][tesp-registry-entry]). Send it your token only if you trust SURF
with it: anyone who runs a service that receives your token can act as you
until the token expires.

1. In Krini, open the menu in the sidebar and select **Copy access
   token** (see [Log in](krini.md#log-in)).
2. In your terminal, read it into a variable. The prompt shows nothing
   while you paste; press Enter after it:

    ```bash
    read -rs TOKEN; export TOKEN
    ```

The token stays out of your shell history and out of files. It is valid
for about an hour; get a new one from Krini when it expires.

**Check:**

```bash
./ga4gh-cli tes list > /dev/null && echo OK
```

`OK` means TESP accepted your token. For `401` or `403`, see
[Troubleshooting](#troubleshooting).

### 9. Create the task

Write the task as a file, and send it:

```bash
cat > count-words.json <<'EOF'
{
  "name": "count-words",
  "inputs": [{
    "url": "https://raw.githubusercontent.com/elixir-cloud-aai/docs/main/LICENSE",
    "path": "/data/LICENSE",
    "type": "FILE"
  }],
  "executors": [{
    "image": "alpine:3.20",
    "command": ["wc", "/data/LICENSE"]
  }],
  "resources": {"cpu_cores": 1, "ram_gb": 1}
}
EOF
TASK_ID=$(./ga4gh-cli tes create count-words.json)
echo "${TASK_ID:?no task ID}"
```

**Check:** it prints the ID of the task.

`resources` asks for one CPU and 1 GB of memory. TESP gives the task these
as Slurm limits. A task that asks for more than the machine has fails at
once.

### 10. Follow the task and read the result

Check the state every 20 seconds, until the task ends:

```bash
while :; do
  state=$(./ga4gh-cli tes status "$TASK_ID")
  echo "$(date +%T) $state"
  case $state in COMPLETE|*ERROR|CANCELED) break;; esac
  sleep 20
done
./ga4gh-cli tes get "$TASK_ID" FULL | jq -r '.logs[-1].logs[0].stdout'
```

**Result:** the states go from `QUEUED` through `RUNNING` to `COMPLETE`,
and the last command prints the same line as in part 1:

```text
      121      1066      7048 /data/LICENSE
```

## 11. Clean up

Log out of Krini. If you did part 2, remove the token from your terminal:

```bash
unset TOKEN
```

Delete `~/tesp-tutorial` if you don't need the CLI any more. TESP keeps
the record of your task, and other users can see it.

## What TESP can and can't run

| You want | On TESP |
|---|---|
| Inputs from an `https` address | Yes, as in this tutorial. |
| Results on the standard output | Yes, in the logs of the task. |
| Inputs and outputs on S3 | Only on the S3 storage of the Node, which its operator sets. Ask the operator before you use `s3://` addresses. |
| Images from Docker Hub or other registries | Yes. TESP converts them for Apptainer; the first run of an image takes longer. |
| Downloads from the internet inside the task | Yes, over HTTPS. |
| A service that listens on a port, such as RStudio or Jupyter | No. Tasks can't serve ports, or connect to other ports on the machine. So [Run Interactive Services on TES](../tutorials/tes-services/interactive_services_tes.md) doesn't work on TESP. |
| Through proTES, or in [Tutorial: End to End Across Nodes](tutorial-end-to-end.md) | No. TESP isn't behind proTES; call it directly. |
| Private data | No. Other users can see your tasks. |
| Features of TES 1.1.0 | Not all. TESP reports TES 1.0.0: optional file types, filters by state and tag, `ignore_error`, and strict `backend_parameters` aren't supported. |

## Troubleshooting

| What you see | What it means, and what to do |
|---|---|
| **TESP on SURF Research Cloud** isn't in **Select TES Instance** | Reload the page. If it is still missing, the service may be down; check its entry in the [Cloud Registry][elixir-cloud-registry]. |
| `401` | No token, or an expired one, or one that Krini didn't issue. Copy a new token from Krini. |
| `403` | Your account isn't in `ECP_CLN:EOC-Compute`. Apply for compute access (see [Before you start](krini.md#before-you-start)). |
| `401` from `service-info`, which needs no token | The address in `config.json` has `/ga4gh/tes/v1` at the end. Use `https://surfendpoint.srcdevops.src.surf-hosted.nl/tes/v1` as it is. |
| `429` | You sent too many requests at once. Wait a few seconds, and poll less often. |
| `SYSTEM_ERROR` | TESP couldn't fetch an input or the image, or the task asked for more CPUs or memory than the machine has. Check the input address in a browser, and ask for less. |
| `EXECUTOR_ERROR` | The command failed. Its standard error, in the logs, says why. |
| The task stays `QUEUED` | Other tasks use the machine. Wait, or cancel yours with `./ga4gh-cli tes cancel "$TASK_ID"`. |
| The task disappeared, or ended in `SYSTEM_ERROR` while it ran | The service was restarted. TESP loses queued and running tasks on a restart. Create the task again. |

For anything else, write to the operator, at the contact address in the
registry entry of TESP, or to
[cloud-service@elixir-europe.org][elixir-on-cloud-email].

## Where to go next

- Run your own tasks: the [Krini user guide](krini.md) explains all fields,
  and [Use the Command Line](cli.md) all commands of `ga4gh-cli`.
- How TESP is deployed, and its limitations in detail:
  [TESP](../operators/services/tesp.md) for operators.
- Run tasks on the TES services of other Nodes, through proTES: [Tutorial:
  Your First Run in Krini](tutorial-krini.md).

## How this tutorial was tested

Not yet walked end to end as written. Its parts were checked on 9 December
2026: the address of TESP, its service info without a token, and its
answers to the browser of Krini (CORS) at the live service; that Krini
offers TESP in **Select TES Instance**; and that the operator ran a task on
TESP with an LS Login token from Krini on 20 November 2026. The steps of
part 2 follow [Tutorial: Your First Run from the Command
Line](tutorial-cli.md), with the address of TESP. If you follow this
tutorial, please tell us what didn't work: in the
[Discussions][elixir-on-cloud-forum] or in an issue in the [docs
repository](https://github.com/elixir-cloud-aai/docs/issues).

[cli-release]: <https://github.com/ga4gh/ga4gh-sdk/releases/tag/v0.1.0>
[tesp-registry-entry]: <https://elixir-on.cloud/ga4gh/registry/v1/services/8JBVST>
