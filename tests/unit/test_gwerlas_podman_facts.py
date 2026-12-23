"""What the facts module tells the role about a host.

The host is a table of commands and their answers: the module never runs
anything, so the tests need nothing but the module's own imports.
"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'library'))

import gwerlas_podman_facts  # noqa: E402


class Done(Exception):
    def __init__(self, result):
        super().__init__(result)
        self.result = result


class FakeModule:
    """An AnsibleModule on a host holding `commands`.

    `commands` maps a command name to (rc, stdout, stderr). A name it lacks is
    not installed.
    """

    def __init__(self, commands, **params):
        self.commands = commands
        self.params = {'portage': False, 'dnf': False, 'packages': []}
        self.params.update(params)
        self.ran = []

    def get_bin_path(self, name):
        return '/usr/bin/' + name if name in self.commands else None

    def run_command(self, argv):
        self.ran.append(argv)
        answer = self.commands[os.path.basename(argv[0])]
        return answer(argv) if callable(answer) else answer

    def exit_json(self, **result):
        raise Done(result)

    def fail_json(self, **result):
        raise Done(dict(result, failed=True))


def read(commands, **params):
    module = FakeModule(commands, **params)
    with mock.patch.object(gwerlas_podman_facts, 'AnsibleModule',
                           return_value=module):
        try:
            gwerlas_podman_facts.main()
        except Done as done:
            return done.result, module
    raise AssertionError('the module neither exited nor failed')


def facts(commands, **params):
    result, _ = read(commands, **params)
    return result['ansible_facts']['gwerlas_podman']


PODMAN = (0, 'podman version 4.9.3\n', '')
PORTAGE_PRETEND = (
    1,
    '[ebuild  N     ] app-containers/podman-6.0.1  USE="wrapper"\n',
    '',
)


class TestVersion(unittest.TestCase):
    def test_reports_the_installed_version(self):
        self.assertEqual(facts({'podman': PODMAN})['version'], '4.9.3')

    def test_reports_no_version_without_podman(self):
        self.assertIsNone(facts({})['version'])

    def test_reports_no_version_when_podman_fails(self):
        self.assertIsNone(facts({'podman': (125, '', 'boom')})['version'])

    def test_reports_no_version_when_the_output_is_not_a_version(self):
        self.assertIsNone(facts({'podman': (0, 'something else\n', '')})['version'])

    def test_expects_the_installed_version(self):
        self.assertEqual(facts({'podman': PODMAN})['expected_version'], '4.9.3')

    def test_expects_nothing_without_podman_and_without_portage(self):
        self.assertEqual(facts({})['expected_version'], '')


class TestPortage(unittest.TestCase):
    def test_expects_the_version_portage_resolves(self):
        found = facts({'emerge': PORTAGE_PRETEND}, portage=True)
        self.assertEqual(found['expected_version'], '6.0.1')
        self.assertIsNone(found['version'])

    def test_prefers_the_installed_version_and_leaves_portage_alone(self):
        result, module = read(
            {'podman': PODMAN, 'emerge': PORTAGE_PRETEND}, portage=True)
        found = result['ansible_facts']['gwerlas_podman']
        self.assertEqual(found['expected_version'], '4.9.3')
        self.assertFalse([a for a in module.ran if 'emerge' in a[0]])

    def test_refuses_a_portage_that_resolves_nothing(self):
        result, _ = read(
            {'emerge': (1, '', 'ebuild masked\n\nlast line\n')}, portage=True)
        self.assertTrue(result['failed'])
        self.assertIn('exited with 1', result['msg'])
        self.assertIn('ebuild masked | last line', result['msg'])

    def test_refuses_a_host_without_emerge(self):
        result, _ = read({}, portage=True)
        self.assertTrue(result['failed'])
        self.assertIn('emerge is not installed', result['msg'])

    def test_keeps_the_end_of_a_long_output(self):
        lines = ''.join('line %d\n' % n for n in range(30))
        result, _ = read({'emerge': (1, lines, '')}, portage=True)
        tail = ' | '.join('line %d' % n for n in range(20, 30))
        self.assertTrue(result['msg'].endswith(' : ' + tail), result['msg'])

    def test_keeps_the_last_output_line_apart_from_the_first_error_line(self):
        result, _ = read({'emerge': (1, 'out last', 'err first')}, portage=True)
        self.assertTrue(result['msg'].endswith('out last | err first'))

    def test_gives_no_exit_status_without_emerge(self):
        result, _ = read({}, portage=True)
        self.assertNotIn('None', result['msg'])
        self.assertNotIn('exited', result['msg'])

    def test_does_not_ask_portage_when_not_told_to(self):
        _, module = read({'emerge': PORTAGE_PRETEND})
        self.assertEqual(module.ran, [])


class TestDnf(unittest.TestCase):
    def test_expects_the_version_dnf_resolves(self):
        found = facts({'dnf': (0, '6.1.4\n', '')}, dnf=True)
        self.assertEqual(found['expected_version'], '6.1.4')
        self.assertIsNone(found['version'])

    def test_asks_dnf_for_the_newest_podman_alone(self):
        _, module = read({'dnf': (0, '6.1.4\n', '')}, dnf=True)
        self.assertEqual(module.ran, [[
            '/usr/bin/dnf', '--quiet', 'repoquery', '--latest-limit=1',
            '--queryformat', '%{version}\n', 'podman',
        ]])

    def test_expects_a_pre_release_the_way_the_installed_one_is_read(self):
        found = facts({'dnf': (0, '6.0.0~rc1\n', '')}, dnf=True)
        self.assertEqual(found['expected_version'], '6.0.0~rc1')

    def test_skips_a_line_of_noise_before_the_version(self):
        found = facts({'dnf': (0, 'Last metadata check: 1 day ago\n6.1.4\n', '')},
                      dnf=True)
        self.assertEqual(found['expected_version'], '6.1.4')

    def test_prefers_the_installed_version_and_leaves_dnf_alone(self):
        result, module = read({'podman': PODMAN, 'dnf': (0, '6.1.4\n', '')}, dnf=True)
        found = result['ansible_facts']['gwerlas_podman']
        self.assertEqual(found['expected_version'], '4.9.3')
        self.assertEqual(module.ran, [['/usr/bin/podman', '--version']])

    def test_refuses_a_dnf_that_resolves_nothing(self):
        result, _ = read({'dnf': (1, '', 'Error: no repository\n')}, dnf=True)
        self.assertTrue(result['failed'])
        self.assertIn('dnf exited with 1', result['msg'])
        self.assertIn('Error: no repository', result['msg'])

    def test_refuses_a_dnf_that_answers_nothing_and_succeeds(self):
        result, _ = read({'dnf': (0, '', '')}, dnf=True)
        self.assertTrue(result['failed'])
        self.assertIn('dnf did not resolve podman (dnf exited with 0)',
                      result['msg'])

    def test_refuses_a_host_without_dnf(self):
        result, _ = read({}, dnf=True)
        self.assertTrue(result['failed'])
        self.assertIn('dnf is not installed', result['msg'])

    def test_does_not_ask_dnf_when_not_told_to(self):
        _, module = read({'dnf': (0, '6.1.4\n', '')})
        self.assertEqual(module.ran, [])


class TestDocker(unittest.TestCase):
    def test_sees_a_real_docker(self):
        found = facts({'docker': (0, 'Docker version 27.0.1, build x\n', '')})
        self.assertTrue(found['docker_is_real'])

    def test_does_not_take_podmans_wrapper_for_docker(self):
        found = facts({'docker': (0, 'podman version 4.9.3\n', '')})
        self.assertFalse(found['docker_is_real'])

    def test_sees_no_docker_when_the_command_fails(self):
        found = facts({'docker': (1, 'Docker version 27.0.1\n', 'broken')})
        self.assertFalse(found['docker_is_real'])

    def test_sees_no_docker_where_there_is_none(self):
        self.assertFalse(facts({})['docker_is_real'])


class TestPackages(unittest.TestCase):
    def test_asks_nothing_for_no_package(self):
        found = facts({'dnf': (1, '', '')})
        self.assertIsNone(found['packages_found'])

    def test_finds_packages_a_repository_provides(self):
        result, module = read({'dnf': (0, '', '')}, packages=['podman-compose'])
        self.assertTrue(result['ansible_facts']['gwerlas_podman']['packages_found'])
        self.assertEqual(module.ran, [['/usr/bin/dnf', 'list', 'podman-compose']])

    def test_misses_packages_no_repository_provides(self):
        found = facts({'dnf': (1, '', 'No matching Packages')},
                      packages=['podman-compose'])
        self.assertFalse(found['packages_found'])

    def test_misses_a_package_when_another_one_is_found(self):
        def dnf(argv):
            return (0, '', '') if argv[-1] == 'found' else (1, '', '')
        found = facts({'dnf': dnf}, packages=['found', 'missing'])
        self.assertFalse(found['packages_found'])

    def test_finds_every_package_when_each_is_found(self):
        found = facts({'dnf': (0, '', '')}, packages=['a', 'b'])
        self.assertTrue(found['packages_found'])

    def test_misses_packages_without_dnf(self):
        self.assertFalse(facts({}, packages=['podman-compose'])['packages_found'])


class TestNothingChanges(unittest.TestCase):
    def test_never_reports_a_change(self):
        result, _ = read({'podman': PODMAN})
        self.assertFalse(result['changed'])


if __name__ == '__main__':
    unittest.main()
