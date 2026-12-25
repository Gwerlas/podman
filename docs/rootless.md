Rootless users
==============

To let some users using Podman in rootless mode, the `podman_users` have to be
a list of objects formed like this:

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
`password_lock`, `system`, `state` — plus `authorized_keys`:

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

Because podman stores its data in the user's home directory, the role creates
the home when it is missing. A home it creates gets the umask of the privileged
session, `0755` under the usual `0022`. On every home, it gives the owner full
rights, and leaves the rights of the group and of other users as they are.

For every user that gets subordinate ids (every user but `root`, once it
exists or its entry sets `subuid_starts`), it also adds one ACL entry to the
home: execute rights for the user's first subordinate UID. Under
`--userns keep-id`, as a toolbox or a wrapper with `userns: keep-id` runs, that
UID is the root of the user's containers. That UID can cross the home, not
list it. With that entry, `ls -l` and `stat` show the ACL mask in place of the
group bits: a `0700` home reads `0710`, and its group still gets nothing, as
`getfacl` shows.

Without that entry, a home closed to other users stops keep-id containers
only when the home's group is not the user's own primary group, such as a
home owned by `users`. keep-id maps the user's primary group into the
container, so with that group the container's root crosses the home anyway,
and the entry changes nothing. The scenarios check both cases with the
`overlay` storage driver alone, which the role sets or Podman picks.

That entry has two limits:

- adding it recalculates the home's ACL mask, as `setfacl` does by default:
  the mask then grants everything the owning group and the named entries hold.
  A named entry that a narrower mask cut off gets its rights back, such as
  `user:jdoe:r-x` on a `0700` home whose mask is `---`. Read `getfacl` on such
  a home before the first run;
- the home has to be on a file system that supports POSIX ACLs. On one that
  does not, such as a file system mounted with `noacl`, the role fails where
  it used to pass. Set `podman_users` to an empty list to skip rootless mode
  on such a host.

On a host enforcing SELinux, a container store landing outside `/home` — a
`home` of its own, or a `graphroot` named in `podman_storage_config` — is
declared equivalent to the path it would have under `/home`, and relabelled, so
the system reads it as the store it is. Without that, the containers We
provision for that user cannot start. The home's own context is never touched:
it is yours to set.

You can add users quickly calling the `rootless` task alone:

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

[user module]: https://docs.ansible.com/ansible/latest/collections/ansible/builtin/user_module.html

Unexisting users
----------------

For users that doesn't yet exist, we will create them for You through the
`gwerlas.system` role.

To disable missing user creation, set `podman_create_missing_users` to `false`.
In this case, You have to set the `uid` property for each missing users.

Containers running at boot
--------------------------

Declaring a user `system: true` also enables systemd lingering for it, so its
user instance starts with the machine. The rootless units of
`podman_containers` need it: without lingering they only run while that user
has a session open, and `enabled: true` on a container means "until they log
out".
