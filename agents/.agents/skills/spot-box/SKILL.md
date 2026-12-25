---
name: spot-box
description: Get a throwaway AWS spot machine for heavy work (big test suites, builds, load tests, many subagents at once) with a hard budget, its own network, one Postgres per git worktree, and automatic removal. Use when the laptop is hot or jobs queue up, when asked for spot instances or cheap temporary compute, or to run, check or remove a box.
---

# Spot box

One command makes a cheap AWS spot machine, copies your worktree there on every
run, and removes everything at the end. First used on 25 Dec 2026: 16 Graviton
CPUs and 30 GB for about $0.19 an hour, shared by eight agents.

The tool is `scripts/box` in this folder:

    box=~/.agents/skills/spot-box/scripts/box

## Before you start

- **Ask first, with a number.** A box costs money and changes a shared AWS
  account. Get a yes and a budget from Mridul for this piece of work.
- Try `$box up --budget 5 --dry-run` to see the price and the worst case.
- Need less than about 10 minutes of heavy work? Use the laptop.

## Use it

    $box up --budget 5 --hours 8 --go 1.26.10 --node 24 --postgres 18
    $box run 'go test -race ./...'      # from any folder of a git worktree
    $box status                         # state, load, cost so far
    $box get /tmp/report.txt .          # fetch a file
    $box down                           # remove machine, disk, network and key

`up` refuses when the worst case (every hour at the highest bid) passes
`--budget`. The guard covers one box: with several, split the budget yourself.
Other options: `--arch` (`arm64`, the default, or `amd64`), `--type` (picks an
exact machine and its CPU kind with it), `--disk` GB (60), `--idle`
minutes (60), `--region` (`ap-south-1`), `--packages "a b"`, `--pg-args "-c jit=off"`.
`BOX_NAME=x` in front keeps a second box apart. `$box list` shows all of them.

What `run` does:

- Copies tracked and new files. Never `.git`, `node_modules`, `.next`, `.env*`
  or anything in `.gitignore`. Run `npm ci` there once.
- Runs in the same subfolder, in your time zone, and returns the exit code.
- With `--postgres`, gives each worktree its own server, kept in memory.
  `PG*`, `DB_*` and `DATABASE_URL` are set (user, password and database `dev`).
- Runs one job per four CPUs; more wait. In front of `run`: `ALONE=1` keeps the
  box quiet for a measurement, `DB_NAME=x` makes another database, `PGCPUS=2`
  limits Postgres (read when it first starts), `GOMAXPROCS=n`.

Write output files to `/tmp` on the box. The next copy deletes extra files in
the worktree there.

## With subagents

- Their permission check cannot see Mridul's approval and will refuse the box.
  Put his words, the budget and the command in the brief, and say that "no AWS
  access" still means no `aws` commands and no production.
- Give a fallback: if the run is refused, use the laptop with one shared lock,
  `flock /tmp/heavy.lock <command>`. Never look for another way in.
- Sandboxed agents (Codex) need the escalated run for SSH.
- Keep before and after of one comparison on the same machine.

## Rules

- Code and synthetic data only. No credentials, no production data. The machine
  has no AWS role and its network is not connected to production: keep it so.
- AWS can take a spot machine back at two minutes' notice. Keep nothing there
  that you need.
- It ends by itself at `--hours`, or after `--idle` quiet minutes. That stops
  the cost, but the empty network and the key stay: always finish with
  `$box down`, which says so if anything is left.
- If your network changes and the box stops answering: `$box allow`.

## Which type

Spot prices per hour in ap-south-1 on 25 Dec 2026. Check with `--dry-run`.

| Type | Size | Price | Use for |
|---|---|---|---|
| `c8g.large` | 2 CPUs, 4 GB | $0.03 | trying things out |
| `c8g.4xlarge` | 16 CPUs, 32 GB | $0.18 | test suites, several agents |
| `c6g.4xlarge` | 16 CPUs, 32 GB | $0.15 | timings on an older, slower Graviton core |
| `c6a.large` | 2 CPUs, 4 GB | $0.02 | trying things out on amd64 |
| `c6a.4xlarge` | 16 CPUs, 32 GB | $0.17 | amd64 test suites and builds |
| `c7i.4xlarge` | 16 CPUs, 32 GB | $0.29 | amd64 when it must be Intel |

The `c8g` and `c6g` types are arm64 (Graviton); `c6a` (AMD) and `c7i` (Intel)
are amd64. `--arch arm64` picks `c8g.4xlarge` and `--arch amd64` picks
`c6a.4xlarge`. Default to arm64, where each CPU is a full core; on these amd64
types two CPUs share one. Use amd64 for x86-only binaries or images, or to match
an amd64 target. Need both? Run two boxes and split the budget:

    BOX_NAME=arm $box up --budget 2 --arch arm64
    BOX_NAME=amd $box up --budget 2 --arch amd64
    BOX_NAME=amd $box run 'go test ./...'
