Mimic Docker
============

Docker in the $PATH
-------------------

You can mimic Docker throw the `podman_mimic_docker` parameter set to `true`. A
`docker` command is then provided in the `$PATH`, by the most native mean
available on the target Linux distribution:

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

To reach Docker Hub on any distribution, give the full name:
`docker.io/library/<name>`.

`docker compose` follows, as long as `podman_compose_install` is set to `true`
and the installed Podman is `4.7` or upper, which routes it to `podman-compose`
by itself.

If a **real** Docker is already installed on the target host, the role fails
instead of overwriting its `docker` command: remove Docker, or set
`podman_mimic_docker` to `false`.

Daemon socket
-------------

If the installed version of Podman is `3.0` or upper, the service will be
enabled for each `podman_users` and the environment variables `DOCKER_BUILDKIT`
and `DOCKER_HOST` will be respectively set to `0` and
`unix://${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/podman/podman.sock`. The line is
written in double quotes, so each user's shell expands the path.

So you will be able to run Docker in Podman.
