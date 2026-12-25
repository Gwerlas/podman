Optional features
=================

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

`podman_mimic_docker` has [a page of its own](mimic-docker.md).

Podman compose
--------------

The `podman_compose_install` set to `true` will install `podman-compose` if it
is available for the distribution of the targetted host.

On Enterprise Linux that package comes from EPEL, and We do not enable a
third-party repository on your hosts: install `epel-release` yourself, or the
role stops with a message telling You so. Fedora ships the package in its own
repositories, and needs nothing.

Podman toolbox
--------------

The `podman_toolbox_install` set to `true` will install `podman-toolbox` if it
is available for the distribution of the targetted host.

[vars]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/tree/main/vars
