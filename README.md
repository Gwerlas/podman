Podman
======

[![pipeline status](https://gitlab.com/yoanncolin/ansible/roles/podman/badges/main/pipeline.svg)](https://gitlab.com/yoanncolin/ansible/roles/podman/-/commits/main)

Install and configure podman in rootless mode.

GitLab project:
[yoanncolin/ansible/roles/podman](https://gitlab.com/yoanncolin/ansible/roles/podman)

What each release changed: [CHANGELOG.md][changelog]

What it changes
---------------

With no variable set, the role installs Podman and leaves the configuration your
distribution ships as it is, but for two things:

- rootless mode is set up for the user running the play — subordinate ids,
  directories, an ACL entry on its home, and the SELinux label of the container
  store where SELinux is enforced. That is what the role is for; set
  `podman_users` to an empty list to skip it;
- where the distribution's packages do not work out of the box, the role
  fixes what stops them, and nothing more — the cgroup manager and the log
  driver on Debian 11, the firewall driver on Gentoo, the user namespaces on
  EL 7.

Everything else happens only when You describe it.

Quick start
-----------

Install the role and the collections it needs, as [Requirements and
dependencies][docs-requirements] says:

```sh
ansible-galaxy install gwerlas.system gwerlas.podman
ansible-galaxy collection install \
  git+https://gitlab.com/yoanncolin/ansible/collections/system.git,e28bbae6b2388570ff445050cc5c66d1d73c751f \
  'containers.podman:>=1.17.0' 'community.general:>=8.2.0' ansible.posix
```

Then play it. This example is the most compatible with Docker the role can be:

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

Drop the `vars` to get Podman and rootless mode for the user running the play,
and nothing else.

Documentation
-------------

- [Requirements and dependencies][docs-requirements]: what the hosts and the
  controller need;
- [Running the role][docs-running]: facts, tags and check mode;
- [Variables][docs-variables]: where each variable is described;
- [Rootless users][docs-rootless]: `podman_users`;
- [Provisioned containers][docs-containers]: `podman_containers`, with Quadlet
  or generated units;
- [Podman configuration][docs-configuration]: `containers.conf`,
  `registries.conf`, `storage.conf` and `libpod.conf`;
- [Optional features][docs-optional-features]: compose and toolbox;
- [Mimic Docker][docs-mimic-docker]: the `docker` command and its socket;
- [Wrappers][docs-wrappers]: call a command in a container.

License
-------

[BSD 3-Clause License][license].

[changelog]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/CHANGELOG.md
[license]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/LICENSE
[docs-requirements]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/requirements.md
[docs-running]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/running.md
[docs-variables]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/variables.md
[docs-rootless]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/rootless.md
[docs-containers]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/containers.md
[docs-configuration]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/configuration.md
[docs-optional-features]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/optional-features.md
[docs-mimic-docker]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/mimic-docker.md
[docs-wrappers]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/docs/wrappers.md
