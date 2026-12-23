Podman
======

[![pipeline status](https://gitlab.com/yoanncolin/ansible/roles/podman/badges/main/pipeline.svg)](https://gitlab.com/yoanncolin/ansible/roles/podman/-/commits/main)

Install and configure podman in rootless mode.

GitLab project : [yoanncolin/ansible/roles/podman](https://gitlab.com/yoanncolin/ansible/roles/podman)

What each release changed : [CHANGELOG.md][changelog]

What it changes
---------------

With no variable set, the role installs Podman and leaves the configuration
your distribution ships as it is, but for two things :

- rootless mode is set up for the user running the play — subordinate ids,
  directories, an ACL entry on its home, and the SELinux label of the container
  store where SELinux is enforced. That is what the role is for ; set
  `podman_users` to an empty list to skip it ;
- where the distribution's packages do not work out of the box, the role
  fixes what stops them, and nothing more — the cgroup manager and the log
  driver on Debian 11, the firewall driver on Gentoo, the user namespaces on
  EL 7.

Everything else happens only when You describe it.

Requirements
------------

The Linux base system configured with :

- SSH
- Python (for Ansible)
- Sudo, as root and as each user the role acts for
- Package manager ready to use

The role becomes root, and becomes each of these users :

- each user of `podman_users` ;
- the `run_as` of each container, when it is not the user running the play ;
- the `owner` of each image ;
- the `run_as` of each network.

A rule that allows root alone, such as `operator ALL=(root) ALL`, fails at the
first task that becomes one of them. Two rules work :

```text
operator ALL=(ALL) ALL
operator ALL=(root, alice, bob) ALL
```

The first gives no power beyond root's, since root can already become any user.
The second suits a host that lists its users. Name the operator in that list
too, because the role then runs `sudo -u operator`. It does so for the
container store of each `podman_users` entry where SELinux is on, and
`podman_users` defaults to the operator. It does so too for an image `owner` or
a network `run_as` that is the operator.

To hand its temporary files to a user other than root and the operator, Ansible
needs `setfacl`. The role installs `acl` whenever it becomes such a user.

Dependencies
------------

Everything is in the [requirements.yml][requirements] file.

### Collections

For obvious reasons, You'll need the [Containers.Podman][] collection, in
version 1.17 or upper : the role asks Podman itself where a user's container
store lives, through a module older versions do not ship.

```sh
ansible-galaxy collection install 'containers.podman:>=1.17.0'
```

The [Community.General][] collection, version 8.2 or upper, drives the package
managers of Gentoo and Arch Linux and writes the SELinux file context rule a
container store needs :

```sh
ansible-galaxy collection install 'community.general:>=8.2.0'
```

The [Ansible.Posix][] collection applies the kernel settings some
distributions need :

```sh
ansible-galaxy collection install ansible.posix
```

[Ansible.Posix]: https://docs.ansible.com/ansible/latest/collections/ansible/posix/index.html
[Community.General]: https://docs.ansible.com/ansible/latest/collections/community/general/index.html
[Containers.Podman]: https://docs.ansible.com/ansible/latest/collections/containers/podman/index.html

### Roles

The `gwerlas.system` is used for user management when
`podman_create_missing_users` is `true`.

Be sure to have it installed :

```sh
ansible-galaxy install gwerlas.system
```

It has to be installed, but this role never converges it : we only import its
user management tasks, and only when there is a missing user to create. Your
nodes get Podman and what this role needs to set it up, nothing else.

If You want it, play it yourself, it may help You to prepare your node :

```yaml
- name: My playbook
  hosts: all
  roles:
    - role: gwerlas.system
    - role: gwerlas.podman
```

Facts
-----

The role reads your nodes in one run of its `gwerlas_podman_facts` module, and
returns what it read under `ansible_facts.gwerlas_podman` :

- `version` : the installed version of Podman, `null` when there is none ;
- `expected_version` : the installed version, else the one Portage would install
  on Gentoo, else the one `dnf` would install on Enterprise Linux 10, where the
  repositories must answer, else an empty string ;
- `docker_is_real` : whether the `docker` command is Docker, not Podman's own ;
- `packages_found` : whether the compose package is in a repository, on
  Enterprise Linux with `podman_compose_install` ; `null` elsewhere.

You can get the facts only, without doing any changes on your nodes :

```yaml
- name: My playbook
  hosts: all
  tasks:
    - name: Get facts
      ansible.builtin.import_role:
        name: gwerlas.podman
        tasks_from: facts

    - name: Display
      ansible.builtin.debug:
        var: ansible_facts.gwerlas_podman.version
```

Tags
----

You can filter on some specific tasks using this tags :

- `config` : The configuration files
- `packages` : Packages
- `provision` : Provisioned containers, images and networks
- `services` : The Docker socket and environment, with `podman_mimic_docker`.
  The `docker` symlink stays under `packages`
- `users` : Rootless directories, subgids and subuids. It needs the `acl`
  package, which `packages` installs: on a host where `packages` never ran, run
  it first
- `wrappers` : [Wrappers](#wrappers)

On Debian and Ubuntu, run `config` with `packages` (`--tags config,packages`):
the role writes the configuration before it installs podman, and a run of
`packages` alone installs it with none, so its first start settles the store
without it (see [the storage configuration](#storage)).

Check mode
----------

A `--check` run targets a host the role already set up : it shows what a run
would change there. On a fresh host it may fail, as nothing is installed yet
for the tasks that read what Podman reports.

Role Variables
--------------

Every variable the role reads has a default in `defaults/main.yml`. Its type
and its meaning are in `meta/argument_specs.yml`, which Ansible checks at the
start of the role : a variable of the wrong type fails there.

### Podman rootless

To let some users using Podman in rootless mode, the `podman_users` have to be
a list of objects formed like this :

```yaml
podman_users:
  - name: jdoe            # Unix login name (required)
    home: /home/jdoe      # Got from user entries if missing
    uid: 1000             # Used only for users not yet created system wide
    subuid_starts: 100000 # Generated from the user id by default
    subuid_length: 50000  # 65536 by default
    subgid_starts: 100000 # Same as subuid_starts by default
    subgid_length: 50000  # Same as subuid_length by default
```

`subuid_*` and `subgid_*` are this role's own. Every other key goes to
`gwerlas.system`, which creates the user, so an entry takes anything the
[`ansible.builtin.user`][user module] module takes — `shell`, `groups`,
`password_lock`, `system`, `state` — plus `authorized_keys` :

```yaml
podman_users:
  - name: nginx
    system: true
    uid: 300
    shell: /usr/bin/nologin
    password_lock: true
    home: /data/web
    create_home: false
```

[user module]: https://docs.ansible.com/ansible/latest/collections/ansible/builtin/user_module.html

Because podman stores its data in the user's home directory, the role creates
the home when it is missing. A home it creates gets the umask of the privileged
session, `0755` under the usual `0022`. On every home, it gives the owner full
rights, and leaves the rights of the group and of other users as they are.

For every user that gets subordinate ids (every user but `root`, once it
exists or its entry sets `subuid_starts`), it also adds one ACL entry to the
home : execute rights for the user's first subordinate UID. Under
`--userns keep-id`, as a toolbox or a wrapper with `userns: keep-id` runs, that
UID is the root of the user's containers. That UID can cross the home, not
list it. With that entry, `ls -l` and `stat` show the ACL mask in place of the
group bits : a `0700` home reads `0710`, and its group still gets nothing, as
`getfacl` shows.

Without that entry, a home closed to other users stops keep-id containers
only when the home's group is not the user's own primary group, such as a
home owned by `users`. keep-id maps the user's primary group into the
container, so with that group the container's root crosses the home anyway,
and the entry changes nothing. The scenarios check both cases with the
`overlay` storage driver alone, which the role sets or Podman picks.

That entry has two limits :

- adding it recalculates the home's ACL mask, as `setfacl` does by default :
  the mask then grants everything the owning group and the named entries hold.
  A named entry that a narrower mask cut off gets its rights back, such as
  `user:jdoe:r-x` on a `0700` home whose mask is `---`. Read `getfacl` on such
  a home before the first run ;
- the home has to be on a file system that supports POSIX ACLs. On one that
  does not, such as a file system mounted with `noacl`, the role fails where
  it used to pass. Set `podman_users` to an empty list to skip rootless mode
  on such a host.

On a host enforcing SELinux, a container store landing outside `/home` — a
`home` of its own, or a `graphroot` named in `podman_storage_config` — is
declared equivalent to the path it would have under `/home`, and relabelled, so
the system reads it as the store it is. Without that, the containers We
provision for that user cannot start. The home's own context is never touched :
it is yours to set.

You can add users quickly calling the `rootless` task alone :

```yaml
---
- name: Add a user for podman rootless usage
  hosts: all
  vars:
    podman_users:
      - name: jdoe
        uid: 300
  tasks:
    - name: Add John Doe
      ansible.builtin.import_role:
        name: gwerlas.podman
        tasks_from: rootless
```

#### Unexisting users

For users that doesn't yet exist, we will create them for You through the
`gwerlas.system` role.

To disable missing user creation, set `podman_create_missing_users` to `false`.
In this case, You have to set the `uid` property for each missing users.

#### Containers running at boot

Declaring a user `system: true` also enables systemd lingering for it, so its
user instance starts with the machine. The rootless units of
`podman_containers` need it : without lingering they only run while that user
has a session open, and `enabled: true` on a container means "until they log
out".

### Provisioned containers

Each entry of `podman_containers` is a container, with a systemd unit to run
it :

```yaml
podman_containers:
  - name: web              # Container name (required)
    image: docker.io/nginx:latest
    run_as: nginx          # The user the play runs as by default
    enabled: true          # Start the unit at boot, true by default
    state: started         # started by default
    publish:
      - 8080:80
```

`run_as` is the user that owns the container. `root` gets a system unit ;
anyone else a user unit, which runs at boot only for a
[lingering user](#containers-running-at-boot). Leave it out and the container
runs as the user the play runs as — `root` under `become: true`.

`run_as`, `enabled` and `state` are read by this role, which turns them into
the unit described below. Every other key is an option of the
[`containers.podman.podman_container`][podman_container module] module, passed
on as it is : whatever the installed collection supports is available, and a
key it does not know fails the play.

`module_defaults` set for `containers.podman.podman_container` do not reach
these containers : write the options in each entry.

Which unit a container gets depends on the Podman of the host.

[podman_container module]: https://docs.ansible.com/ansible/latest/collections/containers/podman/podman_container_module.html

#### Quadlet units

From Podman 4.4 on, each container is a [Quadlet][] file, `<name>.container`,
in `/etc/containers/systemd/` for `root` and `~/.config/containers/systemd/`
for anyone else. systemd creates the container when it starts the unit,
`<name>.service`, and restarts it on failure, unless the entry sets its own
`restart_policy`.

`enabled: true` adds an `[Install]` section, so the unit starts at boot ;
`enabled: false` leaves it out. `state` is what the unit is now : `started`
starts it, and restarts it when its file changed, `stopped` stops it, `absent`
stops it and removes its file.

`quadlet_filename` renames the file and the unit, and `quadlet_options` adds
lines the module has no option for :

```yaml
podman_containers:
  - name: web
    image: docker.io/nginx:latest
    quadlet_options:
      - AutoUpdate=registry
```

`generate_systemd` has no say over these units. Its `path`, `container_prefix`
and `separator` still tell where the unit of a generated container is, so the
same entry serves a host of each kind.

A host whose containers run on generated units — its Podman was older, or an
earlier release of this role wrote them — switches on the next run : the role
stops, disables and removes each generated unit, and the container it ran,
then starts the Quadlet unit. Removing that container discards anything it
wrote outside a volume : move such data to a volume before the run. The
service is then `<name>.service` rather than `container-<name>.service` : a
unit that depends on it, or a check that watches it, has to follow.

[Quadlet]: https://docs.podman.io/en/latest/markdown/podman-systemd.unit.5.html

#### Generated units

Below Podman 4.4 — Debian 11 and 12, Ubuntu 22.04 — the unit comes from
`podman generate systemd`, `container-<name>.service`, in `/etc/systemd/system/`
for `root` and `~/.config/systemd/user/` for anyone else, and restarts the
container on failure. `generate_systemd` tells podman how to write it :

```yaml
podman_containers:
  - name: web
    image: docker.io/nginx:latest
    generate_systemd:
      container_prefix: app  # app-web.service
```

`enabled: true` enables the unit, and `state` is what the unit is now :
`started` starts it, `stopped` stops it, keeps its container and leaves it
enabled, so it starts again at boot, `absent` stops and disables it, then
removes it with its container. With `enabled: false`,
podman brings the container to its `state` itself and writes the unit without
enabling it, so the container does not come back after a reboot.

When a managed container needs replacement, the role stops its unit, reloads
systemd with the regenerated unit and applies the requested service state.
Containers with unchanged configuration keep running.

### Podman configuration

By default, we let the configuration files of the distribution inchanged,
except for the settings a distribution needs to work at all — Debian 11 runs its
containers with `cgroupfs` and `journald`.

To use a customized configuration, use `podman_*_config` settings. They are
merged into those distribution settings, table by table : a key You name
overrides the distribution's, the others stay. A list is replaced as a whole.

To remove a distribution setting, set it to `null` — a key, or a whole table :

```yaml
podman_containers_config:
  containers:
    log_driver: null
  engine:
    events_logger: file
```

Renders on Debian 11 :

```ini
[engine]
cgroup_manager = "cgroupfs"
events_logger = "file"
```

#### Containers

Use the `podman_containers_config` dictionary to populate the
`/etc/containers/containers.conf` file following the same structure as the toml
described in [`containers.conf`][] man page.

[`containers.conf`]: https://man.archlinux.org/man/containers.conf.5.en

For example :

```yaml
podman_containers_config:
  containers:
    log_driver: journald
  engine:
    cgroup_manager: cgroupfs
```

Will generate the `/etc/containers/containers.conf` bellow :

```ini
[containers]
log_drivers = "journald"

[engine]
cgroup_manager = "cgroupfs"
```

#### Registries

**NOTE** We do not support the deprecated version 1 format.

Use the `podman_registries_config` dictionary to populate the
`/etc/containers/registries.conf` file following the same structure as the toml
described in [`registries.conf`][] man page.

[`registries.conf`]: https://man.archlinux.org/man/containers-registries.conf.5

For example :

```yaml
podman_registries_config:
  unqualified-search-registries:
    - docker.io
  registry:
    - location: my-insecure-registry:5000
      insecure: true
    - location: docker.io
      mirror:
        - location: mirror.gcr.io
```

Will generate the `/etc/containers/registries.conf` bellow :

```ini
unqualified-search-registries = ['docker.io']

[[registry]]
location = "my-insecure-registry:5000"
insecure = true
[[registry]]
location = "docker.io"
[[registry.mirror]]
location = "mirror.gcr.io"
```

#### Storage

Use the `podman_storage_config` dictionary to populate the
`/etc/containers/storage.conf` file following the same structure as the toml
described in [`storage.conf`][] man page.

[`storage.conf`]: https://github.com/containers/storage/blob/main/docs/containers-storage.conf.5.md

For example :

```yaml
podman_storage_config:
  storage:
    driver: zfs
    options:
      zfs:
        mountopt: "nodev"
```

Will generate the `/etc/containers/storage.conf` bellow, on Debian 12 :

```ini
[storage]
driver = "zfs"
runroot = "/run/containers/storage"
graphroot = "/var/lib/containers/storage"

[storage.options.zfs]
mountopt = "nodev"
```

This file replaces the one your distribution ships instead of adding to it, so
the role carries over what that file sets — `metacopy=on` on Fedora, for
instance — and applies your settings over it. Where the distribution ships
none, as Debian 12 and Ubuntu, podman below version 6 still needs a `driver`,
a `runroot` and a `graphroot` once the file exists : the role writes podman's
own. Set a key to `null` to leave it out, knowing that podman may not start
without some of them, and that below version 6 it ignores the driver's options
when no driver is named.

Podman 6 applies a `graphroot` of that file to rootless users too, where
earlier versions used it for root alone, so a `graphroot` written there moves
every user's store into root's directory. The role therefore carries over a
`graphroot` and a `runroot` only where the distribution's own file sets them,
or podman needs them, for the version that is installed. On Gentoo, whose
stable branch carries podman 5 and whose testing branch (`~amd64`) carries
podman 6, it picks the file from the version Portage would install, as
`emerge --pretend` resolves it — the version, not the branch, so a host that
accepts podman 6 gets podman 6's file. Root and each user keep podman's
default store for their mode unless you name a `graphroot` yourself, which
podman 6 then applies to everyone. When Portage cannot resolve podman and none
is installed, the role stops and says so, rather than guess a version.

The role writes its configuration before it installs podman, so the rootful
store is created under it, as long as a run holds the `config` and `packages`
tags together: limited to `packages`, it installs podman first. An Ubuntu 24.04
host provisioned before that, or by a run of `packages` alone, has a store that
recorded no driver, and refuses the one this file names —
`database configuration mismatch`. `podman system reset` recreates that store,
and deletes its containers and images with it.

#### Libpod

Use the `podman_libpod_config` dictionary to populate the
`/etc/containers/libpod.conf` file following the same structure as the toml
described in [`libpod.conf`][] man page.

[`libpod.conf`]: https://manpages.debian.org/unstable/podman/libpod.conf.5.en.html

For example :

```yaml
podman_libpod_config:
  cgroup_manager: cgroupfs
```

Will generate the `/etc/containers/libpod.conf` bellow :

```ini
cgroup_manager = "cgroupfs"
```

### Optional features

The `podman_compose_install`, `podman_toolbox_install` and `podman_mimic_docker`
options enable extra features that rely on distribution packages. The exact
package names mapped to each option are defined in the [`vars/`][vars] files
of this role.

When the corresponding package is **not available** for the target distribution
(for example, `podman-toolbox` is not packaged on Gentoo), the option is
silently a no-op: nothing is installed and no error is raised. This keeps the
role usable across distributions with uneven packaging coverage, at the cost of
masking missing features — check the relevant `vars/` file if You're unsure
whether a given option is actually wired up for your distribution.

### Podman compose

The `podman_compose_install` set to `true` will install `podman-compose` if it
is available for the distribution of the targetted host.

On Enterprise Linux that package comes from EPEL, and We do not enable a
third-party repository on your hosts : install `epel-release` yourself, or the
role stops with a message telling You so. Fedora ships the package in its own
repositories, and needs nothing.

### Podman toolbox

The `podman_toolbox_install` set to `true` will install `podman-toolbox` if it
is available for the distribution of the targetted host.

### Mimic Docker

#### Docker in the $PATH

You can mimic Docker throw the `podman_mimic_docker` parameter set to `true`. A
`docker` command is then provided in the `$PATH`, by the most native mean
available on the target Linux distribution :

| Distribution                   | Provided by                                       |
| ------------------------------ | ------------------------------------------------- |
| Debian like, RedHat like, Arch | the `podman-docker` package                       |
| Gentoo like                    | the `wrapper` USE flag on `app-containers/podman` |
| Others (Debian 11, RedHat 7)   | a `docker` symlink to `podman`, made by this role |

So the scripts calling `docker` will transparently use `podman` instead, or almost.

The role writes `docker.io` as the search registry in
`/etc/containers/registries.conf`, and a drop-in of its own,
`/etc/containers/registries.conf.d/99-mimic-docker.conf`, that sets `docker.io`
as the only search registry, or the `unqualified-search-registries` of
`podman_registries_config` when it holds one, and `short-name-mode` to
`permissive`. Podman reads the drop-ins after `registries.conf`, in the order of
their names, so this one overrides the drop-in of a distribution that sets other
search registries and enforces short names, as AlmaLinux 10 and Gentoo do:
without it, a short name fails without a TTY. With `podman_mimic_docker` set to
`false`, the role removes it.

The drop-in applies to every user of the host, not only to the `docker` command.
A user opts out with a drop-in of the same name in
`~/.config/containers/registries.conf.d`. On Podman 5, a user's own
`~/.config/containers/registries.conf` makes Podman skip every system drop-in,
and so does `CONTAINERS_REGISTRIES_CONF`.

The role leaves the aliases of the distribution alone, so a name that the
distribution aliases keeps its alias, since aliases are resolved before the
search registries. For example, `hello-world` is aliased to
`quay.io/podman/hello` on some distributions, so `docker run hello-world` does
not print Docker's greeting there.

To reach Docker Hub on any distribution, give the full name :
`docker.io/library/<name>`.

`docker compose` follows, as long as `podman_compose_install` is set to `true`
and the installed Podman is `4.7` or upper, which routes it to `podman-compose`
by itself.

If a **real** Docker is already installed on the target host, the role fails
instead of overwriting its `docker` command : remove Docker, or set
`podman_mimic_docker` to `false`.

#### Daemon socket

If the installed version of Podman is `3.0` or upper, the service will be
enabled for each `podman_users` and the environment variables `DOCKER_BUILDKIT`
and `DOCKER_HOST` will be respectively set to `0` and
`unix://${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/podman/podman.sock`. The line is
written in double quotes, so each user's shell expands the path.

So you will be able to run Docker in Podman.

### Wrappers

You can add some wrappers to call some commands transparently :

For example, run molecule without installing it (and its dependencies) on
your system :

```yaml
podman_wrappers:
  - command: molecule
    image: gwerlas/molecule
    env:
      CONTAINER_CONNECTION: docker
      MOLECULE_CONTAINERS_BACKEND: podman
    interactive: true
    network: host
    security_opt: label=disable
    volume:
      - $HOME/.cache/molecule:/root/.cache/molecule
      - $HOME/.vagrant.d:/root/.vagrant.d
      - /run/libvirt:/run/libvirt
      - /var/lib/libvirt:/var/lib/libvirt
      - /var/tmp:/var/tmp
    wrapper_extras:
      env_patterns:
        - ^ANSIBLE_
        - ^MOLECULE_
      openstack_cli: true
      podman_socket: true
      same_pwd: true
      ssh_auth_sock: true
```

Most of arguments are the same as `podman run` parameters, we support almost
all of the [ansible podman_container module][] arguments plus :

- `username`: Username to use when authenticating to remote registries.
- `password`: Password to use when authenticating to remote registries.
- `can_extends`: Let the options a caller exports in `CONTAINER_OPTS` reach
  `podman run`, ahead of the wrapper's own. Defaults to `false`.

`can_extends` is for a script of yours that tunes a wrapper for one call :

```sh
CONTAINER_OPTS="--volume $PWD/certs:/etc/ssl/private:ro" molecule test
```

Leave it to `false` otherwise : the wrapper then starts from an empty
`CONTAINER_OPTS`, so a variable of that name lingering in a shell never reaches
a container behind your back.

A bind mount source declared in `volume` is created as a directory if it
doesn't exist yet, just before the container starts. This lets a wrapper
mount a path that only comes into existence once the command has run, such
as a per-project cache.

Named volumes and anonymous volumes are left to Podman, which already
creates those itself. The two are told apart by Podman's own rule — a source
that doesn't begin with a `.` or a `/` names a volume — applied where Podman
applies it, to the value your shell hands over. A variable therefore works
for either : `$HOME/.cache/foo` is pre-created as a directory, a variable
holding a volume name is left alone. A leading `~` is not expanded, in the
wrapper no more than in `podman run` itself.

The source is read off the entry at its colon, so that colon has to be in
the `volume` entry itself. A single variable carrying both halves — `$MOUNT`,
with `MOUNT=/data:/data` — leaves nothing to read : the wrapper pre-creates
nothing and Podman fails with `statfs /data: no such file or directory`.
Keep the destination literal and give the variable the source alone :
`$MOUNT:/data`.

#### A script for each caller

The options of a wrapper are the same for every caller. `wrapper_extras.script`
gives each caller its own: POSIX shell lines that the wrapper runs as the
caller, after every other extra and right before `podman run`. They see
`CONTAINER_OPTS` as built so far, and the caller's environment (`$HOME`, `$PWD`,
`$XDG_RUNTIME_DIR`…). They may add to `CONTAINER_OPTS`, or set it anew to run
with their options alone.

This is how a wrapper that several users of one host run mounts the system
libvirt for the members of the `libvirt` group, and gives the others their own
session :

```yaml
podman_wrappers:
  - command: virsh
    image: gwerlas/libvirt-client
    wrapper_extras:
      script: |
        case " $(id -nG) " in
          *" libvirt "*)
            CONTAINER_OPTS="$CONTAINER_OPTS -v /run/libvirt:/run/libvirt" ;;
          *)
            CONTAINER_OPTS="$CONTAINER_OPTS -v ${XDG_RUNTIME_DIR:?}/libvirt:/run/libvirt" ;;
        esac
```

The wrapper is `/bin/sh`, so keep to POSIX. It has no `set -u`: a variable that
is not set reads as empty. The role does not check the script. Ansible reads a
`{{`, `{%` or `{#` in the value as a template, so write a script that holds one
with `!unsafe`:

```yaml
      script: !unsafe |
        …
```

[ansible podman_container module]: https://docs.ansible.com/ansible/latest/collections/containers/podman/podman_container_module.html

You can add (or remove) the supported parameters list editing the
`podman_wrappers_autofill` variable. You also can editing the default values
editing the `podman_wrappers_values` variable.

Its pull policy follows the Podman installed on the host : `newer` from 3.4
on, and no `--pull` at all below, where `newer` does not exist — Podman then
applies its own default. Setting an option to `null` in a wrapper drops it,
the defaults included : `pull: null` leaves the policy to Podman on every host.

Example Playbook
----------------

An exemple of the way to be the more compatible with Docker as You can :

```yaml
---
- name: Docker compatible
  hosts: all
  roles:
    - name: gwerlas.system
    - name: gwerlas.podman
      vars:
        podman_mimic_docker: true
```

License
-------

[BSD 3-Clause License][license].

[changelog]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/CHANGELOG.md
[requirements]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/requirements.yml
[vars]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/tree/main/vars
[license]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/LICENSE
