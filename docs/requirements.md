Requirements and dependencies
=============================

Requirements
------------

The Linux base system configured with:

- SSH
- Python (for Ansible)
- Sudo, as root and as each user the role acts for
- Package manager ready to use

The role becomes root, and becomes each of these users:

- each user of `podman_users`;
- the `run_as` of each container, when it is not the user running the play;
- the `owner` of each image;
- the `run_as` of each network.

A rule that allows root alone, such as `operator ALL=(root) ALL`, fails at the
first task that becomes one of them. Two rules work:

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

The role requires the `gwerlas.system` collection on every run: its statically
imported tasks use the collection's facts and unsupported-settings plugins.
The collection requires `ansible-core` 2.19 or later. Install its exact
revision, pinned in `requirements.yml`, with:

```sh
ansible-galaxy collection install \
  git+https://gitlab.com/yoanncolin/ansible/collections/system.git,e28bbae6b2388570ff445050cc5c66d1d73c751f
```

For obvious reasons, You'll need the [Containers.Podman][] collection, in
version 1.17 or upper: the role asks Podman itself where a user's container
store lives, through a module older versions do not ship.

```sh
ansible-galaxy collection install 'containers.podman:>=1.17.0'
```

The [Community.General][] collection, version 8.2 or upper, drives the package
managers of Gentoo and Arch Linux and writes the SELinux file context rule a
container store needs:

```sh
ansible-galaxy collection install 'community.general:>=8.2.0'
```

The [Ansible.Posix][] collection applies the kernel settings some
distributions need:

```sh
ansible-galaxy collection install ansible.posix
```

### Roles

The `gwerlas.system` role is used for user management when
`podman_create_missing_users` is `true`.

Be sure to have it installed:

```sh
ansible-galaxy install gwerlas.system
```

It has to be installed, but this role never converges it: we only import its
user management tasks, and only when there is a missing user to create. Your
nodes get Podman and what this role needs to set it up, nothing else.

If You want it, play it yourself, it may help You to prepare your node:

```yaml
- name: My playbook
  hosts: all
  roles:
    - role: gwerlas.system
    - role: gwerlas.podman
```

[Ansible.Posix]: https://docs.ansible.com/ansible/latest/collections/ansible/posix/index.html
[Community.General]: https://docs.ansible.com/ansible/latest/collections/community/general/index.html
[Containers.Podman]: https://docs.ansible.com/ansible/latest/collections/containers/podman/index.html
[requirements]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/requirements.yml
