Wrappers
========

You can add some wrappers to call some commands transparently:

For example, run molecule without installing it (and its dependencies) on
your system:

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
all of the [ansible podman_container module][] arguments plus:

- `username`: Username to use when authenticating to remote registries.
- `password`: Password to use when authenticating to remote registries.
- `can_extends`: Let the options a caller exports in `CONTAINER_OPTS` reach
  `podman run`, ahead of the wrapper's own. Defaults to `false`.

`can_extends` is for a script of yours that tunes a wrapper for one call:

```sh
CONTAINER_OPTS="--volume $PWD/certs:/etc/ssl/private:ro" molecule test
```

Leave it to `false` otherwise: the wrapper then starts from an empty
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
for either: `$HOME/.cache/foo` is pre-created as a directory, a variable
holding a volume name is left alone. A leading `~` is not expanded, in the
wrapper no more than in `podman run` itself.

The source is read off the entry at its colon, so that colon has to be in
the `volume` entry itself. A single variable carrying both halves — `$MOUNT`,
with `MOUNT=/data:/data` — leaves nothing to read: the wrapper pre-creates
nothing and Podman fails with `statfs /data: no such file or directory`.
Keep the destination literal and give the variable the source alone:
`$MOUNT:/data`.

[ansible podman_container module]: https://docs.ansible.com/ansible/latest/collections/containers/podman/podman_container_module.html

You can add (or remove) the supported parameters list editing the
`podman_wrappers_autofill` variable. You also can editing the default values
editing the `podman_wrappers_values` variable.

Its default pull policy follows the Podman installed on the host: `newer` from
3.4 on, and no `--pull` at all below, where Podman applies its own default. The
role reports `pull: newer` only when a wrapper's merged values ask for it.
`podman_on_unsupported` chooses what to do, and defaults to
`gwerlas_system_on_unsupported`: `ignore` and `warn` record the setting in
`ansible_facts.gwerlas_system.unsupported`, while `fail` stops and names it. A
wrapper with `pull: null` or `pull: always` does not ask for `newer` and is not
reported.

On a host that already has Podman, the role checks this before changing the
host. On a new host, it checks after installing Podman because that is when its
version becomes known. Since configuration precedes package installation, a
`fail` policy on a new host may stop after the role has written its Podman
configuration and installed Podman.

A script for each caller
------------------------

The options of a wrapper are the same for every caller. `wrapper_extras.script`
gives each caller its own: POSIX shell lines that the wrapper runs as the
caller, after every other extra and right before `podman run`. They see
`CONTAINER_OPTS` as built so far, and the caller's environment (`$HOME`, `$PWD`,
`$XDG_RUNTIME_DIR`…). They may add to `CONTAINER_OPTS`, or set it anew to run
with their options alone.

This is how a wrapper that several users of one host run mounts the system
libvirt for the members of the `libvirt` group, and gives the others their own
session:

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
