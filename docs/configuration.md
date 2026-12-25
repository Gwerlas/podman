Podman configuration
====================

By default, we let the configuration files of the distribution inchanged,
except for the settings a distribution needs to work at all — Debian 11 runs its
containers with `cgroupfs` and `journald`.

To use a customized configuration, use `podman_*_config` settings. They are
merged into those distribution settings, table by table: a key You name
overrides the distribution's, the others stay. A list is replaced as a whole.

To remove a distribution setting, set it to `null` — a key, or a whole table:

```yaml
podman_containers_config:
  containers:
    log_driver: null
  engine:
    events_logger: file
```

Renders on Debian 11:

```ini
[engine]
cgroup_manager = "cgroupfs"
events_logger = "file"
```

Containers
----------

Use the `podman_containers_config` dictionary to populate the
`/etc/containers/containers.conf` file following the same structure as the toml
described in [`containers.conf`][] man page.

[`containers.conf`]: https://man.archlinux.org/man/containers.conf.5.en

For example:

```yaml
podman_containers_config:
  containers:
    log_driver: journald
  engine:
    cgroup_manager: cgroupfs
```

Will generate the `/etc/containers/containers.conf` bellow:

```ini
[containers]
log_drivers = "journald"

[engine]
cgroup_manager = "cgroupfs"
```

Registries
----------

> [!note]
> We do not support the deprecated version 1 format.

Use the `podman_registries_config` dictionary to populate the
`/etc/containers/registries.conf` file following the same structure as the toml
described in [`registries.conf`][] man page.

[`registries.conf`]: https://man.archlinux.org/man/containers-registries.conf.5

For example:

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

Will generate the `/etc/containers/registries.conf` bellow:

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

Storage
-------

Use the `podman_storage_config` dictionary to populate the
`/etc/containers/storage.conf` file following the same structure as the toml
described in [`storage.conf`][] man page.

[`storage.conf`]: https://github.com/containers/storage/blob/main/docs/containers-storage.conf.5.md

For example:

```yaml
podman_storage_config:
  storage:
    driver: zfs
    options:
      zfs:
        mountopt: "nodev"
```

Will generate the `/etc/containers/storage.conf` bellow, on Debian 12:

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
a `runroot` and a `graphroot` once the file exists: the role writes podman's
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

Libpod
------

Use the `podman_libpod_config` dictionary to populate the
`/etc/containers/libpod.conf` file following the same structure as the toml
described in [`libpod.conf`][] man page.

[`libpod.conf`]: https://manpages.debian.org/unstable/podman/libpod.conf.5.en.html

For example:

```yaml
podman_libpod_config:
  cgroup_manager: cgroupfs
```

Will generate the `/etc/containers/libpod.conf` bellow:

```ini
cgroup_manager = "cgroupfs"
```
