#!/usr/bin/python
# -*- coding: utf-8 -*-

# Runs on the target, whose Python the role supports down to the oldest platform
# of its scenarios: no f-string, no annotation.
from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: gwerlas_podman_facts
short_description: Read what the gwerlas.podman role needs from the host
description:
  - Reads the host in one run, and changes nothing on it.
  - Returns what it read under C(ansible_facts.gwerlas_podman). The role
    decides what to do with it.
options:
  portage:
    description:
      - Ask Portage which version it would install, when Podman is not
        installed yet. It resolves like the install does, so run the module
        with the privileges of the install.
    type: bool
    default: false
  dnf:
    description:
      - Ask C(dnf) which version it would install, when Podman is not
        installed yet. It reads the repositories the install reads, so run the
        module with the privileges of the install.
    type: bool
    default: false
  packages:
    description:
      - Packages to look up in the repositories the host trusts, with C(dnf).
    type: list
    elements: str
    default: []
attributes:
  check_mode:
    support: full
  facts:
    support: full
author:
  - Gwerlas
"""

EXAMPLES = r"""
- name: Read the host
  gwerlas_podman_facts:
    portage: "{{ ansible_facts.pkg_mgr == 'portage' }}"
    dnf: "{{ ansible_facts.pkg_mgr in ['dnf', 'dnf5'] }}"
- name: Show the installed version
  ansible.builtin.debug:
    var: ansible_facts.gwerlas_podman.version
"""

RETURN = r"""
ansible_facts:
  description: The facts it reads.
  returned: always
  type: dict
  contains:
    gwerlas_podman:
      description: What the role reads from the host.
      type: dict
      contains:
        version:
          description:
            - The installed version of Podman, C(null) when there is none.
          type: str
          sample: "4.9.3"
        expected_version:
          description:
            - The installed version, else the one Portage would install when
              I(portage) is set, else the one C(dnf) would install when I(dnf)
              is set, else an empty string.
          type: str
          sample: "5.4.2"
        docker_is_real:
          description:
            - Whether the C(docker) command is Docker. Podman's own wrapper
              answers C(podman version), so it does not count.
          type: bool
        packages_found:
          description:
            - Whether every package of I(packages) is in a repository, or
              installed. C(null) when I(packages) is empty.
          type: bool
"""

import re

from ansible.module_utils.basic import AnsibleModule

# How much of Portage's output a failure message carries: the end of it holds
# the reason.
TAIL_LINES = 10


def read_version(module):
    command = module.get_bin_path('podman')
    if command is None:
        return None
    # `podman system info` would open the store, and the database it creates then
    # pins the graph driver before the role has written the storage.conf naming
    # it. `--version` opens nothing.
    rc, out, _ = module.run_command([command, '--version'])
    match = re.match(r'\S+ version (\S+)', out) if rc == 0 else None
    return match.group(1) if match else None


def resolve_with_portage(module):
    # `emerge --pretend` resolves like the install does, where `portageq
    # best_visible` reads the package alone and ignores its masked dependencies.
    # The exit status says nothing: the USE flags the role writes come after this
    # read, so a first run exits 1 on "USE changes are necessary" and still names
    # the version, which the flags do not change.
    command = module.get_bin_path('emerge')
    if command is None:
        return '', None, ['emerge is not installed']
    rc, out, err = module.run_command([
        command, '--pretend', '--noreplace', '--nospinner', '--color', 'n',
        'app-containers/podman',
    ])
    versions = re.findall(r'app-containers/podman-([0-9][0-9.]*)', out)
    tail = [line for line in out.splitlines() + err.splitlines() if line.strip()]
    return (versions[0] if versions else ''), rc, tail[-TAIL_LINES:]


def resolve_with_dnf(module):
    # The newest build the enabled repositories hold, which is what an install
    # without a version takes. One line a build: an empty answer exits 0, so the
    # output is what says whether dnf resolved anything.
    command = module.get_bin_path('dnf')
    if command is None:
        return '', None, ['dnf is not installed']
    rc, out, err = module.run_command([
        command, '--quiet', 'repoquery', '--latest-limit=1',
        '--queryformat', '%{version}\n', 'podman',
    ])
    versions = re.findall(r'^([0-9]\S*)$', out, re.MULTILINE)
    tail = [line for line in out.splitlines() + err.splitlines() if line.strip()]
    return (versions[0] if versions else ''), rc, tail[-TAIL_LINES:]


def packages_found(module, packages):
    if not packages:
        return None
    command = module.get_bin_path('dnf')
    if command is None:
        return False
    # `list`, not `list --available`: the latter finds nothing once a package is
    # installed.
    # One call a package: `dnf list a b` exits 0 as soon as one pattern matches.
    return all(module.run_command([command, 'list', name])[0] == 0
               for name in packages)


def main():
    module = AnsibleModule(
        argument_spec={
            'portage': {'type': 'bool', 'default': False},
            'dnf': {'type': 'bool', 'default': False},
            'packages': {'type': 'list', 'elements': 'str', 'default': []},
        },
        supports_check_mode=True,
    )

    version = read_version(module)
    expected = version or ''
    resolvers = [
        ('portage', 'Portage', 'emerge', 'app-containers/podman', resolve_with_portage),
        ('dnf', 'dnf', 'dnf', 'podman', resolve_with_dnf),
    ]
    for option, manager, command, package, resolve in resolvers:
        if not module.params[option] or version is not None:
            continue
        # Without a version the role cannot tell which of Podman's storage bases
        # to write, and the wrong one breaks either rootless Podman (6) or
        # Podman itself (5).
        expected, rc, tail = resolve(module)
        if not expected:
            module.fail_json(
                msg='%s did not resolve %s%s, so the role cannot tell which '
                    'version it will install, nor which storage.conf that '
                    'version needs. Fix what %s reports, then run the role '
                    'again : %s'
                    % (manager, package,
                       '' if rc is None else ' (%s exited with %s)' % (command, rc),
                       command, ' | '.join(tail)))

    docker = module.get_bin_path('docker')
    docker_is_real = False
    if docker is not None:
        rc, out, _ = module.run_command([docker, '--version'])
        docker_is_real = rc == 0 and out.startswith('Docker')

    module.exit_json(
        changed=False,
        ansible_facts={
            'gwerlas_podman': {
                'version': version,
                'expected_version': expected,
                'docker_is_real': docker_is_real,
                'packages_found': packages_found(module, module.params['packages']),
            },
        },
    )


if __name__ == '__main__':
    main()
