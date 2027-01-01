Development guide
=================

This guide keeps what is specific to the role: how to run its scenarios, its
layout, the rules that are its own. The rest is in the
[engineering handbook][handbook], which binds every contribution here. As an
Ansible role, it is also bound by the family's reference guide, the
[`gwerlas.system` collection's CONTRIBUTING.md][collection-guide], and by the
[principles][collection-principles] that guide enforces. The pages this role's
work touches most:

- [Collection guide][collection-guide]: tags, modules before tasks, a file the
  distribution ships, variables, changelog;
- [Principles][collection-principles]: what users can rely on;
- [Code][handbook-code]: choices, tests, YAML;
- [Git][handbook-git]: commits, issue references;
- [Documentation][handbook-documentation]: who reads what, where a rationale
  lives, Markdown;
- [CI][handbook-ci];
- [Supported platforms][handbook-platforms];
- [Releases][handbook-releases];
- [Issues and merge requests][handbook-mr].

Requirements
------------

Install and configure :

- libvirt / QEMU, with a running storage pool
- molecule
- molecule-plugins
- ansible-lint

The scenarios boot a VM per platform from an upstream cloud image, with the
create, prepare and destroy playbooks of the `gwerlas.system` collection, which
drive libvirt through `community.libvirt`. [Its Molecule
documentation][collection-molecule] says how they work, which environment
variables they read and how to run them in a user's libvirt session. There is no
Vagrant, and no container driver either : Podman is the subject of this role,
and a rootless Podman cannot nest inside a rootless container — `newuidmap` has
no subuid range left to map.

`.claude/settings.json` ships a Claude Code hook that runs `ansible-lint` on
every edited YAML file, so a syntax error surfaces at edit time rather than in
the pipeline. It is skipped when the tool is missing, so it never blocks a
contributor who has not installed it.

Adding a new distribution or version
------------------------------------

The images the scenarios boot are the collection's, in its
[`playbooks/vars/molecule_platforms.yml`][collection-platforms]. A platform it
does not list is added there first, then here. The list of officially supported
platforms lives in
[`molecule/shared/platforms.yml`](molecule/shared/platforms.yml). It holds what
Galaxy needs (`galaxy_info.platforms` in `meta/main.yml`), which the
collection's list has not.

After editing it, run the sync script to refresh `meta/main.yml` :

```sh
python3 scripts/sync-meta-platforms.py
```

Install `ruamel.yaml` at the version the `sync-meta-platforms` job pins in
[`.gitlab-ci.yml`](.gitlab-ci.yml) to run it. That job fails when
`meta/main.yml` is not what the script gives, and prints the difference with
this command.

Each scenario's `molecule.yml` picks a subset of the collection's platforms by
name, with its own `groups` / `memory` / `vcpus` overrides. Two scenarios
wanting the same subset share one file rather than repeating it — `service`,
`wrapper` and `closed-home` link their `molecule.yml` to `default`'s, and what
makes a scenario itself is said in its `converge.yml`. Break a link the day the
lists have to differ, not before.

`gentoo-testing` is the Gentoo image again, with the testing branch (`~amd64`)
accepted for podman by `prepare.yml`, because that is where podman 6 is while
the stable branch carries podman 5. It has no `galaxy:` key in `platforms.yml`,
as Galaxy lists a distribution once. `default`'s `molecule.yml` lists it next to
`gentoo`, which keeps covering the stable branch, and the scenarios linked to it
boot both.

When a platform enters and leaves the list is the handbook's
[Supported platforms][handbook-platforms] page. An entry leaves
`platforms.yml` and `meta/main.yml` at once, the sync script doing the second.

`default` holds the one-line `create.yml` and `destroy.yml` that import the
collection's playbooks by name; `become-user`, `mimic-docker`, `tagged-run` and
`upgrade` name them in `provisioner.playbooks`, and the scenarios linked to
`default`'s `molecule.yml` link them. `molecule/shared/prepare.yml` is the
shared preparation: `default`, `service` and `wrapper` link theirs to it,
`mimic-docker` and `tagged-run` name it, and `become-user`, `closed-home` and
`upgrade` import it before preparing more. Molecule ignores `molecule/shared/`
as a scenario because it carries no `molecule.yml`.

`prepare.yml` stays minimal on purpose : it imports the collection's
preparation, then enables EPEL on Enterprise Linux and accepts the testing
branch on `gentoo-testing`, and stops there. Nothing converges `gwerlas.system`
— this role only imports its user management — so a converge exercises Podman on
a stock cloud image, which is the point. What a platform needs beyond that
baseline is a gap in the role, not something prepare should paper over.

### Distribution defaults

What [an empty inventory changes][principle-empty] is, for this role, Podman
installed and rootless mode set up for the user running the play. Beyond that
the role corrects the distribution's configuration only where its packages do
not work out of the box. A value the role would merely prefer, or upstream's
default where the distribution chose otherwise, has no place in `vars/`.
`README.md` lists what the role changes on its own ; keep that list in step.

Those corrections go in the files of the `vars` directory. Each configuration
file the role renders reads two dictionaries, named after the file : the
distribution's `_podman_<file>_defaults`, set in `vars/`, and the user's
`podman_<file>_config`, merged over it. `storage.conf` reads a third one
beneath them, `_podman_storage_base`, also set in `vars/` : the base of the
third case of [a file the distribution ships][collection-file]. Copy its keys as
the distribution ships them — leaving out empty lists and tables — and add
nothing it does not set. Where the distribution ships no file and podman cannot
run on one lacking some keys, the base holds podman's own values for them, as
`vars/debian-like.yml` does.

| File                              | Distribution                  | User                       |
| --------------------------------- | ----------------------------- | -------------------------- |
| `/etc/containers/containers.conf` | `_podman_containers_defaults` | `podman_containers_config` |
| `/etc/containers/registries.conf` | `_podman_registries_defaults` | `podman_registries_config` |
| `/etc/containers/storage.conf`    | `_podman_storage_defaults`    | `podman_storage_config`    |
| `/etc/containers/libpod.conf`     | `_podman_libpod_defaults`     | `podman_libpod_config`     |

Look at the `vars/debian11.yml` for example.

The `docker` key of `_podman_package_groups` deserves a special mention : when
it is defined, the role assumes the distribution provides its own `docker`
wrapper (the `podman-docker` package for most of them). Define it **empty** when
the wrapper comes from somewhere else, like the `wrapper` USE flag on Gentoo :
this prevents the role from creating its own symlink over it.

Target properties : `vars/` files and issue labels
--------------------------------------------------

`tasks/facts.yml` reads a handful of properties off the target and loads
`vars/<value>.yml` for each one it finds, from the least specific to the most :

```text
<os_family>-like.yml                    debian-like, redhat-like, gentoo-like
<os_family><major>-like.yml             redhat7-like
<distribution><major>.yml               debian11, debian12
<distribution>-<release>.yml            ubuntu-jammy
```

The last file loaded wins, so a value lives in the file named after the
property it is *actually* true of, and the narrowest one that still covers
every target it applies to. Refining a value at a narrower level is deliberate
— `debian-like.yml` can set a default that `ubuntu-jammy.yml` overrides. What
to avoid is setting the same value at two levels by accident : the wider one is
then silently dead.

The axis is a property of the **target**, never of this repository's own
layout.

Issue labels follow the same rule, one step wider : an issue carries what it is
true *of* — `gentoo` for something true of Gentoo hosts, `molecule` or `ci` for
the project's own machinery. What an issue never carries is the directory it
happens to touch. An issue true of every target carries no dimension label at
all, and that absence is the correct answer rather than an oversight. On top of
that, one label for the kind : `bug`, `feature` or `tech-debt`.

Package manager specific tasks
------------------------------

If a distribution needs some work before its packages are installed, drop a
`tasks/packages/<pkg_mgr>.yml` file, named after the `ansible_facts.pkg_mgr`
fact. It is automatically included by `tasks/packages.yml` when it exists,
before the installation.

`tasks/packages/portage.yml` is the current example : it writes the USE flags in
`/etc/portage/package.use/podman` **before** the first `emerge`, so Podman is
built right away with the expected features, and notifies the `Rebuild`
handler so an already installed Podman, and whichever of its dependencies
the flags name, is rebuilt with `--newuse --deep` when the flags change.

Run tests
---------

Test the role with its defaults on every supported platform :

```sh
molecule test
```

Test the Docker mimicry, including `docker compose` :

```sh
molecule test -s mimic-docker
```

Test the provisioning of users, images and containers, with the rootless
systemd units and a reboot :

```sh
molecule test -s service
```

Test that a host whose containers run on the units `podman generate systemd`
wrote, left by its prepare step, converges to Quadlet units, on the platforms
whose Podman has Quadlet :

```sh
molecule test -s upgrade
```

Test the wrappers, and what their first call has to create :

```sh
molecule test -s wrapper
```

Test that homes closed before the role came stay closed, and that their users'
containers run there, under `--userns keep-id` too :

```sh
molecule test -s closed-home
```

Test that a container run as a user outside `podman_users`, on a host without
`acl`, converges, the role bringing `acl` back :

```sh
molecule test -s become-user
```

Test that a run limited to `users`, then to `services`, runs its part and no
other, on a host that never had a full run :

```sh
molecule test -s tagged-run
```

The role and the `gwerlas.system` collection come from GitLab, at the versions
in `requirements.yml`; the other collections come from Galaxy and keep their
listed version ranges. The CI lint jobs use `galaxy-from-git` for the Git
dependencies. The `tagged-run` and `tags` jobs install the role and collections
from `requirements.yml`; their Ansible images already have the other
collections those jobs use. Molecule's shell dependency manager forces the role
install so a changed version replaces the cached copy, then installs
collections without forcing a download of the collections the Molecule image
already has. Since no Molecule image ships `gwerlas.system`, every scenario
needs GitLab reachable to install that collection. Galaxy is needed only when
another listed collection is missing.

Every scenario but `tagged-run` runs Molecule's `check` step after
`idempotence` : the role converges in check mode on the host it just set up, as
the handbook's [Dry-run a host already set up][handbook-dry-run] asks. The
sequence is set once, in `.config/molecule/config.yml`, which Molecule merges
under each scenario's `molecule.yml`. `tagged-run` writes its own sequence,
which converges the role by tag and never whole, so it has no `idempotence` to
follow.

The other scenarios converge the whole role, so none of them runs a tag on its
own. Four tags run alone in a container : the `tagged-run` job does it for
`wrappers` and `provision`, and `tagged-run-root` does for `config` and
`packages`, in the same image as root, which they need. Reproduce the first with
the image it uses :

```sh
podman run --rm -v "$PWD":/role:Z -e TAG=wrappers gwerlas/ansible:14.0.0-debian /role/jobs/tagged-run
```

Run it in that image only: the playbook converges `localhost`.

`users` is in neither job : the image lacks `python3-apt`, which the package
facts it reads need, and `acl`, which its subordinate-id step calls. `services`
needs systemd as PID 1, which the container lacks, so its tasks would skip and
show nothing. The `tagged-run` scenario runs those two on a VM : `config` and
`packages` first, which install `acl`, then `users`, then `services`, each in a
run of its own, with probes of the host after each. Each job run checks that the
wrapper, the configuration and the subordinate ids appear only when their own
tag was asked for, and that podman is installed after `packages`. The image
ships podman, so that last check cannot tell that `packages` ran.

The `tags` job checks the list itself, with `jobs/check-tags`, which needs no
host : the script holds its own copy of the tags and reads no documentation, and
each task of the role carries exactly one. A new part of the role gets a tag on
its import in `tasks/main.yml`, a line in that script, and one in the "Tags"
list of `docs/running.md`.

What the role reads from a host is read by one module,
`library/gwerlas_podman_facts.py`, which runs on the target : keep it to the
Python of the oldest platform the scenarios boot. Its tests answer for the host
with a table of commands and run without one, in the `unit` job :

```sh
python3 -m unittest discover -s tests/unit
```

`default` boots every platform this role supports. Comment out what you don't
need in a scenario's `molecule.yml` while developing : a full run is thirteen
VMs.

Gentoo is the slow one, and it cannot be helped : the official binhost is built
against an OpenRC profile, so its Podman carries `-systemd` and is refused by
the systemd profile of the cloud image. The role drives USE flags itself
anyway, which invalidates any binary package. Count about four minutes of
`emerge` on twelve cores.

### What no pipeline runs

No pipeline runs a Molecule scenario: each boots libvirt VMs from a cloud image,
which the shared runners cannot. A green pipeline therefore leaves each promise
below unchecked, until a run on a workstation shows it. Every scenario but
`tagged-run` also guards two promises for what it sets up: a second run changes
nothing, and a run with `--check` works on a host already set up.

- `default`: the version fact matches the Podman installed, and a container runs
  as the user the play runs as and as root, the root one on a published port.
- `mimic-docker`: `docker run` reaches Docker Hub by a full name and by a short
  one, `docker compose` answers from Podman 4.7 on, and `DOCKER_HOST` in a login
  shell names the user's Podman socket.
- `service`:
  - the containers of root and of a lingering user start again after a reboot,
    one declared `state: stopped` included, and one declared `enabled: false`
    does not. From Podman 4.4 on, their units are Quadlet ones and restart on
    failure;
  - a changed container is replaced without a restart of an unchanged one, and
    one declared absent goes with its unit;
  - an option of a container that the role does not name reaches it;
  - root and a rootless user each keep their own store, and the settings of the
    role's files apply beside the distribution's;
  - under SELinux, a store outside the default path gets its label.
- `wrapper`:
  - the scripts of `podman_wrappers_path` create a missing bind mount source on
    their first call, and leave a named volume to Podman;
  - they send `--pull newer` only from Podman 3.4 on. Below, the role records
    the setting as unsupported or fails, as it is told;
  - `script` and the caller's `CONTAINER_OPTS` change the options sent only
    where the wrapper asks for it, and `same_pwd` sends the directory of the
    call.
- `closed-home`: a user's containers run in a home left closed, with and without
  `--userns keep-id`. The home keeps its rights and lets in one subordinate UID
  alone.
- `become-user`: on a host without `acl`, the role installs it, and a user
  outside `podman_users` gets its image, container and network.
- `upgrade`: a host whose containers run on units podman generated converges to
  Quadlet: the generated files and units are gone, and each container runs once,
  from its Quadlet unit.
- `tagged-run`: on a host that never had a full run, `config` and `packages`
  together install Podman and leave the parts of `users` and `services` undone,
  `users` then does its part without the one of `services`, and `services` does
  its own.

libvirt connection and storage pool
-----------------------------------

The collection's playbooks read the environment variables its
[documentation][collection-molecule] lists: the libvirt connection, the storage
pool, the memory and vCPUs of the VMs, and what a run in a user's libvirt
session sets. That page also says how the pool caches the base images and what a
destroy leaves in it.

`MOLECULE_MEMORY` and `MOLECULE_VCPUS` override what the scenario asks for,
which is what you want when a run compiles rather than installs. They apply to
every platform of the run, so pair them with `-p` : `default` creates thirteen
VMs, and thirteen times sixteen gigabytes is not a number your workstation has.

```sh
MOLECULE_MEMORY=16 MOLECULE_VCPUS=12 molecule test -p gentoo
```

Develop / Debug
---------------

```sh
molecule create
molecule converge
molecule login -h <instance_name>
# Do your changes by hand
molecule verify
```

Editing tasks
-------------

`yamllint` and `ansible-lint` leave habits to the author. Most are the
handbook's, in [Code][handbook-code], and the collection guide's, in
[the module, not our own version of it][collection-module]: use the tool that
exists, state choices rather than defaults, quote YAML only where the parser
needs it. Two are this role's.

**Where `command` is the tool that exists.** The module is not always the
obvious one: `ansible.builtin.stat` reads a path's SELinux context with
`get_selinux_context`, `containers.podman.podman_system_info` answers where the
container store lives. `restorecon` is a fair use of
`command` — nothing wraps it — and then the arguments go in `argv`, never in
`cmd`, which is a line to be split and will tear a Jinja expression into pieces
the day one holds a space.

**A scalar wherever the module coerces one.** A parameter declared
`type: list, elements: str` accepts a bare string and wraps it itself, so a
single value is written as one:

```yaml
community.general.portage:
  package: app-containers/podman
```

The list-of-one form reads as a multi-package call nobody trimmed.

Naming variables
----------------

Every variable the role defines for itself, loop and registered variables
included, starts with `_podman_`; the ones a user may set start with `podman_`.
`ansible-lint` only checks that once the role sits under `roles/<name>/`, which
is how a user installs it, so the `ansible-lint-installed` job lints a copy
there. To reproduce it locally, from any directory :

```sh
jobs/ansible-lint-installed
```

Editing templates
-----------------

`ansible-lint` does not read `.j2` files, so a template broken at the syntax
level would ship through a green pipeline. The `j2lint` job covers that, and
only runs when a template changes. To reproduce it locally :

```sh
pip install -r j2lint-requirements.txt
j2lint templates/ --ignore jinja-statements-indentation jinja-statements-delimiter
```

Both ignored rules are explained in `.gitlab-ci.yml`, next to the job.

Whether a template renders the right thing is covered by the scenario that uses
it — `mimic-docker` for `portage.use.j2`, `service` for the `containers.conf` /
`registries.conf` / `storage.conf` family — and those need a workstation, see
[What no pipeline runs](#what-no-pipeline-runs). So a template change is
reviewed by what it renders, as [Code][handbook-code-test] says.

Editing documentation
---------------------

### Markdown conventions

`markdownlint` checks every `*.md` against the conventions of the handbook's
[Markdown][handbook-markdown] section, recorded, with their rationale, in
`.markdownlint.yaml`. To run it locally:

```sh
markdownlint-cli2 "**/*.md" "!.ansible"
```

The `!.ansible` is for local runs only : `ansible-galaxy install` drops
`gwerlas.system` there, and its documentation is not ours to lint. A CI job
starts from a fresh clone and has no such directory. `CHANGELOG.md` is left out
by `.markdownlint-cli2.yaml`: it is generated, and its HTML anchors and `*`
bullets break rules the role follows.

It fixes much of what it finds on its own with `--fix` — bullets, indentation,
blank lines, bare URLs. What it cannot fix is line length, which is on you.

A line whose overflow contains no space is not reported : a long URL or a
reference-style link definition has nothing to wrap on. That is also the way
out when a link makes a sentence overflow — move the URL to a `[name]:`
definition at the end of the file rather than splitting the link across two
lines.

The `links` job checks the links of `README.md` and `docs/` offline, with
`tests/links/test_links.py`: a relative link has to lead to a file, and to a
heading when it names one. The README's links to this project's own files on
GitLab, which Ansible Galaxy needs absolute, are read from the checkout. A link
to another site is not checked. To run it:

```sh
python3 -m unittest discover -s tests/links
```

### Where a rationale lives

A reason lives in exactly one home, the others pointing at it. The handbook's
[Where a rationale lives][handbook-rationale] says how to choose and gives the
three tests by deletion. This role's homes:

| Home                      | What it holds                                        |
| ------------------------- | ---------------------------------------------------- |
| Code comment              | what this line does, and under which rule            |
| `CONTRIBUTING` / `README` | what the reader has to be able to predict or do      |
| Commit message            | what changes, and why it is right                    |
| Issue                     | the problem or the need, and why it matters          |
| Merge request             | how we know: what was run, measured, tried, dropped  |
| Decision record           | a lasting choice: its context, the options set aside |
| Upstream documentation    | the rule itself, whenever the rule is not ours       |

Submit your changes
-------------------

Merge request in Gitlab.

Everything is written in English, as the [handbook][handbook] asks, and commits
follow [Git][handbook-git]: atomic, with their tests and documentation in the
same commit, and the issue referenced from the body, never the subject. The
[changelog entry](#changelog) that settles an issue links it too.

A change extends the molecule scenario that fits: an existing one where it does,
`mimic-docker` for anything about the `docker` command, `service` for the
rootless units, `wrapper` for the scripts in `podman_wrappers_path`,
`closed-home` for what the role does to a user's home, `become-user` for the
users the role becomes outside `podman_users`, `tagged-run` for what a tag runs,
`default` for the role's own defaults.

Changelog
---------

A change a user can notice comes with a fragment in `changelogs/fragments/`,
as the handbook's [Releases][handbook-releases] page says. A fragment is a YAML
file whose keys are the sections of
[antsibull-changelog](https://ansible.readthedocs.io/projects/antsibull-changelog/),
each holding a list of sentences:

```yaml
bugfixes:
  - Render the mirrors of a registry. (`#NN <https://gitlab.com/yoanncolin/ansible/roles/podman/-/issues/NN>`__)
```

An entry that settles an issue ends with that link, written as above and
rendered `[#NN](…)` in `CHANGELOG.md`; the handbook's
[Changelog][handbook-changelog] says why. `CHANGELOG.md` is
generated from the fragments and never edited: the `changelog` job runs
`antsibull-changelog lint`, then `antsibull-changelog generate`, and fails when
`CHANGELOG.md` is not what that gives.

Tagging a release
-----------------

What a tag publishes, and how to number and log a release, is the handbook's
[Releases][handbook-releases] page. Here the `import` job pushes the role to
Ansible Galaxy.

The release merge request runs `antsibull-changelog release --version X.Y.Z
--date YYYY-MM-DD`, since `changelogs/config.yaml` sets the project in "other
project" mode, which has no `galaxy.yml` to take them from. The
`changelog-release` job, which `import` waits for, fails a tag that leaves a
fragment behind or that `changelogs/changelog.yaml` does not hold a release
for; `jobs/changelog-release` runs the same check locally, with
`CI_COMMIT_TAG` set.

Galaxy imports from the GitHub mirror of the role, which GitLab updates on its
own schedule. The `import` job (`jobs/import`) therefore waits until
`git ls-remote --tags https://github.com/gwerlas/podman refs/tags/$CI_COMMIT_TAG`
answers, for ten minutes at most (40 tries, 15 seconds apart). Past that it
fails, saying the mirror does not have the tag yet. The variables `MIRROR_URL`,
`MIRROR_WAIT_ATTEMPTS` and `MIRROR_WAIT_DELAY` set the mirror, the number of
tries and the seconds between them. Retry the job once the
mirror has the tag; if it does not get it, force a sync of the mirror in the
project's repository settings. To publish by hand, with the mirror up to date
and a Galaxy token in `GALAXY_TOKEN`, run `ansible-galaxy role import --token
"$GALAXY_TOKEN" Gwerlas podman`.

[`.gitattributes`](.gitattributes) lists what stays out of the archive users
install: Molecule, CI, the job scripts, the changelog sources, the tagged-run
playbook, linter and editor settings, this guide. A new file that only serves
development belongs in that list.

[handbook]: https://gitlab.com/yoanncolin/handbook/-/blob/main/README.md
[handbook-code]: https://gitlab.com/yoanncolin/handbook/-/blob/main/code.md
[handbook-dry-run]: https://gitlab.com/yoanncolin/handbook/-/blob/main/code.md#dry-run-a-host-already-set-up
[handbook-code-test]: https://gitlab.com/yoanncolin/handbook/-/blob/main/code.md#test-what-the-user-gets
[handbook-git]: https://gitlab.com/yoanncolin/handbook/-/blob/main/git.md
[handbook-documentation]: https://gitlab.com/yoanncolin/handbook/-/blob/main/documentation.md
[handbook-markdown]: https://gitlab.com/yoanncolin/handbook/-/blob/main/documentation.md#markdown
[handbook-rationale]: https://gitlab.com/yoanncolin/handbook/-/blob/main/documentation.md#where-a-rationale-lives
[handbook-ci]: https://gitlab.com/yoanncolin/handbook/-/blob/main/ci.md
[handbook-platforms]: https://gitlab.com/yoanncolin/handbook/-/blob/main/platforms.md
[handbook-releases]: https://gitlab.com/yoanncolin/handbook/-/blob/main/releases.md
[handbook-changelog]: https://gitlab.com/yoanncolin/handbook/-/blob/main/releases.md#changelog
[handbook-mr]: https://gitlab.com/yoanncolin/handbook/-/blob/main/issues-and-merge-requests.md
[collection-guide]: https://gitlab.com/yoanncolin/ansible/collections/system/-/blob/main/CONTRIBUTING.md
[collection-molecule]: https://gitlab.com/yoanncolin/ansible/collections/system/-/blob/main/docs/dev/molecule.md
[collection-platforms]: https://gitlab.com/yoanncolin/ansible/collections/system/-/blob/main/playbooks/vars/molecule_platforms.yml
[collection-file]: https://gitlab.com/yoanncolin/ansible/collections/system/-/blob/main/CONTRIBUTING.md#a-file-the-distribution-ships
[collection-module]: https://gitlab.com/yoanncolin/ansible/collections/system/-/blob/main/CONTRIBUTING.md#the-module-not-our-own-version-of-it
[collection-principles]: https://gitlab.com/yoanncolin/ansible/collections/system/-/blob/main/docs/principles.md
[principle-empty]: https://gitlab.com/yoanncolin/ansible/collections/system/-/blob/main/docs/principles.md#3-an-empty-inventory-changes-almost-nothing
