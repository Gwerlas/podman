Variables
=========

Every variable the role reads has a default in `defaults/main.yml`. Its type and
its meaning are in [`meta/argument_specs.yml`][argument-specs], which Ansible
checks at the start of the role: a variable of the wrong type fails there.

The pages below say how to use them, by what you want to do:

- `podman_users` and `podman_create_missing_users`: [Rootless
  users](rootless.md);
- `podman_containers`: [Provisioned containers](containers.md);
- `podman_containers_config`, `podman_registries_config`,
  `podman_storage_config` and `podman_libpod_config`: [Podman
  configuration](configuration.md);
- `podman_compose_install` and `podman_toolbox_install`: [Optional
  features](optional-features.md);
- `podman_mimic_docker`: [Mimic Docker](mimic-docker.md);
- `podman_wrappers`, `podman_wrappers_path`, `podman_wrappers_values` and
  `podman_wrappers_autofill`: [Wrappers](wrappers.md);
- `podman_on_unsupported`: `ignore`, `warn` or `fail` for settings Podman cannot
  express; `null` follows `gwerlas_system_on_unsupported`. See
  [Wrappers](wrappers.md).

`podman_images`, `podman_networks`, `podman_retries` and `podman_delay` are
described in [`meta/argument_specs.yml`][argument-specs] alone.

[argument-specs]: https://gitlab.com/yoanncolin/ansible/roles/podman/-/blob/main/meta/argument_specs.yml
