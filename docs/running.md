Running the role
================

Facts
-----

The role reads your nodes in one run of its `gwerlas_podman_facts` module, and
returns what it read under `ansible_facts.gwerlas_podman`:

- `version`: the installed version of Podman, `null` when there is none;
- `expected_version`: the installed version, else the one Portage would install
  on Gentoo, else the one `dnf` would install on Enterprise Linux 10, where the
  repositories must answer, else an empty string;
- `docker_is_real`: whether the `docker` command is Docker, not Podman's own;
- `packages_found`: whether the compose package is in a repository, on
  Enterprise Linux with `podman_compose_install`; `null` elsewhere.

You can get the facts only, without doing any changes on your nodes:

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

You can filter on some specific tasks using this tags:

- `config`: The configuration files
- `packages`: Packages
- `provision`: Provisioned containers, images and networks
- `services`: The Docker socket and environment, with `podman_mimic_docker`.
  The `docker` symlink stays under `packages`
- `users`: Rootless directories, subgids and subuids. It needs the `acl`
  package, which `packages` installs: on a host where `packages` never ran, run
  it first
- `wrappers`: [Wrappers](wrappers.md)

On Debian and Ubuntu, run `config` with `packages` (`--tags config,packages`):
the role writes the configuration before it installs podman, and a run of
`packages` alone installs it with none, so its first start settles the store
without it (see [the storage configuration](configuration.md#storage)).

Check mode
----------

A `--check` run targets a host the role already set up: it shows what a run
would change there. On a fresh host it may fail, as nothing is installed yet
for the tasks that read what Podman reports.
