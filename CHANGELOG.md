# gwerlas\.podman Release Notes

**Topics**

- <a href="#v0-15-0">v0\.15\.0</a>
    - <a href="#release-summary">Release Summary</a>
    - <a href="#minor-changes">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide">Breaking Changes / Porting Guide</a>
    - <a href="#bugfixes">Bugfixes</a>
- <a href="#v0-14-1">v0\.14\.1</a>
    - <a href="#release-summary-1">Release Summary</a>
    - <a href="#bugfixes-1">Bugfixes</a>
- <a href="#v0-14-0">v0\.14\.0</a>
    - <a href="#release-summary-2">Release Summary</a>
    - <a href="#minor-changes-1">Minor Changes</a>
    - <a href="#bugfixes-2">Bugfixes</a>
- <a href="#v0-13-0">v0\.13\.0</a>
    - <a href="#release-summary-3">Release Summary</a>
    - <a href="#breaking-changes--porting-guide-1">Breaking Changes / Porting Guide</a>
- <a href="#v0-12-0">v0\.12\.0</a>
    - <a href="#release-summary-4">Release Summary</a>
    - <a href="#minor-changes-2">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide-2">Breaking Changes / Porting Guide</a>
    - <a href="#bugfixes-3">Bugfixes</a>
- <a href="#v0-11-0">v0\.11\.0</a>
    - <a href="#release-summary-5">Release Summary</a>
    - <a href="#minor-changes-3">Minor Changes</a>
    - <a href="#security-fixes">Security Fixes</a>
- <a href="#v0-10-2">v0\.10\.2</a>
    - <a href="#release-summary-6">Release Summary</a>
    - <a href="#bugfixes-4">Bugfixes</a>
- <a href="#v0-10-1">v0\.10\.1</a>
    - <a href="#release-summary-7">Release Summary</a>
    - <a href="#bugfixes-5">Bugfixes</a>
- <a href="#v0-10-0">v0\.10\.0</a>
    - <a href="#release-summary-8">Release Summary</a>
    - <a href="#minor-changes-4">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide-3">Breaking Changes / Porting Guide</a>
    - <a href="#bugfixes-6">Bugfixes</a>
- <a href="#v0-9-0">v0\.9\.0</a>
    - <a href="#release-summary-9">Release Summary</a>
    - <a href="#minor-changes-5">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide-4">Breaking Changes / Porting Guide</a>
    - <a href="#bugfixes-7">Bugfixes</a>
- <a href="#v0-8-0">v0\.8\.0</a>
    - <a href="#release-summary-10">Release Summary</a>
    - <a href="#minor-changes-6">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide-5">Breaking Changes / Porting Guide</a>
- <a href="#v0-7-1">v0\.7\.1</a>
    - <a href="#release-summary-11">Release Summary</a>
    - <a href="#bugfixes-8">Bugfixes</a>
- <a href="#v0-7-0">v0\.7\.0</a>
    - <a href="#release-summary-12">Release Summary</a>
    - <a href="#minor-changes-7">Minor Changes</a>
- <a href="#v0-6-0">v0\.6\.0</a>
    - <a href="#release-summary-13">Release Summary</a>
    - <a href="#minor-changes-8">Minor Changes</a>
- <a href="#v0-5-2">v0\.5\.2</a>
    - <a href="#release-summary-14">Release Summary</a>
    - <a href="#minor-changes-9">Minor Changes</a>
    - <a href="#bugfixes-9">Bugfixes</a>
- <a href="#v0-5-1">v0\.5\.1</a>
    - <a href="#release-summary-15">Release Summary</a>
    - <a href="#bugfixes-10">Bugfixes</a>
- <a href="#v0-5-0">v0\.5\.0</a>
    - <a href="#release-summary-16">Release Summary</a>
    - <a href="#minor-changes-10">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide-6">Breaking Changes / Porting Guide</a>
- <a href="#v0-4-1">v0\.4\.1</a>
    - <a href="#release-summary-17">Release Summary</a>
    - <a href="#bugfixes-11">Bugfixes</a>
- <a href="#v0-4-0">v0\.4\.0</a>
    - <a href="#release-summary-18">Release Summary</a>
    - <a href="#minor-changes-11">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide-7">Breaking Changes / Porting Guide</a>
    - <a href="#bugfixes-12">Bugfixes</a>
- <a href="#v0-3-3">v0\.3\.3</a>
    - <a href="#release-summary-19">Release Summary</a>
    - <a href="#bugfixes-13">Bugfixes</a>
- <a href="#v0-3-2">v0\.3\.2</a>
    - <a href="#release-summary-20">Release Summary</a>
    - <a href="#bugfixes-14">Bugfixes</a>
- <a href="#v0-3-1">v0\.3\.1</a>
    - <a href="#release-summary-21">Release Summary</a>
    - <a href="#bugfixes-15">Bugfixes</a>
- <a href="#v0-3-0">v0\.3\.0</a>
    - <a href="#release-summary-22">Release Summary</a>
    - <a href="#minor-changes-12">Minor Changes</a>
- <a href="#v0-2-0">v0\.2\.0</a>
    - <a href="#release-summary-23">Release Summary</a>
    - <a href="#minor-changes-13">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide-8">Breaking Changes / Porting Guide</a>
- <a href="#v0-1-0">v0\.1\.0</a>
    - <a href="#release-summary-24">Release Summary</a>
    - <a href="#minor-changes-14">Minor Changes</a>

<a id="v0-15-0"></a>
## v0\.15\.0

<a id="release-summary"></a>
### Release Summary

The role needs the <code>gwerlas\.system</code> collection and <code>ansible\-core</code> 2\.19 or later\. On Podman before 3\.4\, it leaves <code>pull\: newer</code> out of the wrappers and reports it\: a warning by default\, a failure at the <code>fail</code> level\. The documentation has its own pages\.

<a id="minor-changes"></a>
### Minor Changes

* Add <code>podman\_on\_unsupported</code> \(<code>ignore</code>\, <code>warn</code> or <code>fail</code>\)\, which says what to do with a wrapper setting the installed Podman cannot express\, today <code>pull\: newer</code> before 3\.4\. Unset\, it follows <code>gwerlas\_system\_on\_unsupported</code>\. \([\#51](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/51)\)
* Keep the README to an overview and a quick start\, and move the rest of the documentation to pages under <code>docs/</code>\. \([\#49](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/49)\)
* Take the <code>gwerlas\.system</code> role from GitLab when installing <code>requirements\.yml</code>\. \([\#69](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/69)\)

<a id="breaking-changes--porting-guide"></a>
### Breaking Changes / Porting Guide

* On Podman before 3\.4\, report <code>pull\: newer</code> when a wrapper sets no <code>pull</code>\, since <code>podman\_wrappers\_values</code> now asks for it whatever the version\: the run warns\, or stops when <code>gwerlas\_system\_on\_unsupported</code> is <code>fail</code>\. The wrappers written are the same as before\. To say nothing\, set <code>podman\_on\_unsupported\: ignore</code>\. \([\#51](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/51)\)
* Require the pinned <code>gwerlas\.system</code> collection and <code>ansible\-core</code> 2\.19 or later\. Install the collection as <code>docs/requirements\.md</code> shows\, at the revision <code>requirements\.yml</code> pins\. \([\#51](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/51)\)

<a id="bugfixes"></a>
### Bugfixes

* A wrapper that sets <code>pull\: newer</code> itself no longer fails on Podman 3\.0 and 3\.1\, which reject the option\: below 3\.4\, the role leaves it out at the <code>ignore</code> and <code>warn</code> levels of the policy\. \([\#51](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/51)\)

<a id="v0-14-1"></a>
## v0\.14\.1

<a id="release-summary-1"></a>
### Release Summary

Give Docker clients the path of the user\'s socket when mimicking Docker\.

<a id="bugfixes-1"></a>
### Bugfixes

* With podman\_mimic\_docker\, DOCKER\_HOST in /etc/profile\.d/podman\.sh now holds the path of the user\'s socket\, where it held the text \"\$XDG\_RUNTIME\_DIR\" and no Docker client found the socket\. A login shell without XDG\_RUNTIME\_DIR gets /run/user/UID\. A host holding the old line gets it replaced\. \([\#68](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/68)\)

<a id="v0-14-0"></a>
## v0\.14\.0

<a id="release-summary-2"></a>
### Release Summary

Reach Docker Hub by a short name when mimicking Docker\, keep rootless stores in their homes on Enterprise Linux 10\, and install <code>acl</code> whenever the role becomes another user\.

<a id="minor-changes-1"></a>
### Minor Changes

* On Enterprise Linux 10 without podman\, the role asks dnf which version it would install\, to write the storage\.conf that version needs\. The repositories must answer\, or the run stops and says what dnf reported\. \([\#63](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/63)\)
* With <code>podman\_mimic\_docker</code>\, write a drop\-in under <code>/etc/containers/registries\.conf\.d</code> that sets <code>docker\.io</code> as the only search registry and a short\-name mode that needs no TTY\, so a short name reaches Docker Hub on AlmaLinux 10 and Gentoo\. Remove it when <code>podman\_mimic\_docker</code> is false\. \([\#66](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/66)\)

<a id="bugfixes-2"></a>
### Bugfixes

* Install <code>acl</code> whenever the role becomes a user other than root and the one running the play\. A container\'s <code>run\_as</code>\, an image\'s <code>owner</code> or a network\'s <code>run\_as</code> outside <code>podman\_users</code> got none\, and Ansible failed to set permissions on its temporary files\. \([\#67](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/67)\)
* Rootless users\' container stores stay in their homes on Enterprise Linux 10 with podman 6\. Before\, the storage\.conf the role wrote named root\'s store\, and these users could not pull or run anything\. Hosts with podman 5 keep the file they had\. \([\#63](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/63)\)
* Say in the README that the sudo rule must allow root and each user the role becomes\. \([\#67](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/67)\)

<a id="v0-13-0"></a>
## v0\.13\.0

<a id="release-summary-3"></a>
### Release Summary

Read the host in one module run\, whose results live under <code>ansible\_facts\.gwerlas\_podman</code>\.

<a id="breaking-changes--porting-guide-1"></a>
### Breaking Changes / Porting Guide

* Read the host in one run of the <code>gwerlas\_podman\_facts</code> module\, which returns what it read under <code>ansible\_facts\.gwerlas\_podman</code>\. The <code>podman\_version</code> fact is now <code>ansible\_facts\.gwerlas\_podman\.version</code>\. The <code>podman\_packages</code> fact is gone\, as the packages are the role\'s own business\. A playbook that reads either has to follow\. \([\#41](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/41)\)

<a id="v0-12-0"></a>
## v0\.12\.0

<a id="release-summary-4"></a>
### Release Summary

Give each part of the role a tag of its own\, which a run limited to <code>packages</code> feels\, and check public variables at the start of the role\.

<a id="minor-changes-2"></a>
### Minor Changes

* Give <code>podman\_containers\_config</code>\, <code>podman\_registries\_config</code>\, <code>podman\_storage\_config</code> and <code>podman\_libpod\_config</code> an empty default\, and declare every public variable in the argument spec\, so a variable of the wrong type fails at the start of the role\. \([\#40](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/40)\)

<a id="breaking-changes--porting-guide-2"></a>
### Breaking Changes / Porting Guide

* Tag the configuration <code>config</code> instead of <code>packages</code>\, so a run limited to <code>packages</code> no longer writes the configuration files\. On Debian and Ubuntu\, which start podman as they install it\, run <code>\-\-tags config\,packages</code> to keep the configuration written before the packages\. \([\#42](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/42)\)

<a id="bugfixes-3"></a>
### Bugfixes

* Tag the Docker socket and environment <code>services</code>\, so a run limited to a tag no longer skips them by having none\. \([\#42](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/42)\)

<a id="v0-11-0"></a>
## v0\.11\.0

<a id="release-summary-5"></a>
### Release Summary

Keep users\' homes closed to other local users\, and let a wrapper give each caller its own options\.

<a id="minor-changes-3"></a>
### Minor Changes

* Let a wrapper give each caller its own options with the <code>script</code> key of <code>wrapper\_extras</code>\, shell lines the wrapper runs as its caller\, after the other extras and right before <code>podman run</code>\. \([\#60](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/60)\)

<a id="security-fixes"></a>
### Security Fixes

* Stop opening the home of every <code>podman\_users</code> entry to all local users\. The role keeps the rights a home gives its group and other users\, and gives execute rights on it to the user\'s first subordinate UID alone\, through an ACL entry\, so that containers run under <code>\-\-userns keep\-id</code> still start\. A home that is <code>0755</code> today stays so\, but a home the system or another role closes now stays closed\. Whatever relied on the role opening it\, such as a web server serving <code>\~/public\_html</code>\, needs that access from somewhere else\. The home has to be on a file system with POSIX ACLs \(on one mounted <code>noacl</code> the role now fails\)\, and adding the entry recalculates the home\'s ACL mask\, so read what the README\'s rootless section says before the first run\. \([\#59](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/59)\)

<a id="v0-10-2"></a>
## v0\.10\.2

<a id="release-summary-6"></a>
### Release Summary

Stop the generated units before replacing their containers on Podman older than 4\.4\.

<a id="bugfixes-4"></a>
### Bugfixes

* On hosts with Podman older than 4\.4\, such as Debian 11\, Debian 12 and Ubuntu 22\.04\, stop generated systemd units before replacing their containers to prevent automatic restarts during replacement\.

<a id="v0-10-1"></a>
## v0\.10\.1

<a id="release-summary-7"></a>
### Release Summary

Fix the links of the README on the Galaxy page\.

<a id="bugfixes-5"></a>
### Bugfixes

* The README links to the changelog\, the requirements\, the vars files and the license by their address on GitLab\, so that they also work on the role\'s Ansible Galaxy page\, where relative links led nowhere\.

<a id="v0-10-0"></a>
## v0\.10\.0

<a id="release-summary-8"></a>
### Release Summary

Run containers on Quadlet units\, and keep what each distribution configures\.

<a id="minor-changes-4"></a>
### Minor Changes

* Carry over to <code>storage\.conf</code> what the <code>storage\.conf</code> of each distribution sets\, instead of losing it as soon as a storage option is set\.
* Keep the development files out of the archive published on Ansible Galaxy\.
* Stop requiring <code>jmespath</code> on the controller\. \([\#25](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/25)\)

<a id="breaking-changes--porting-guide-3"></a>
### Breaking Changes / Porting Guide

* On Gentoo\, stop writing a <code>registries\.conf</code> that makes <code>docker\.io</code> the search registry\. Set it with <code>podman\_registries\_config</code>\, or let <code>podman\_mimic\_docker</code> add it\. \([\#29](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/29)\)
* Pass the whole entry of <code>podman\_containers</code> to <code>containers\.podman\.podman\_container</code>\, so that every option of the installed collection works\. A key the module does not know now fails the play\, where the role ignored it\; and <code>module\_defaults</code> set for <code>containers\.podman\.podman\_container</code> no longer reach these containers\: write the options in each entry\. \([\#27](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/27)\)
* Render a <code>podman\_wrappers</code> template under the variable <code>\_podman\_wrapper</code> instead of <code>wrapper</code>\, as the role no longer lets its loop variables take the name of a user\'s\. A template of your own\, set with the <code>template</code> key of a wrapper\, that reads <code>wrapper</code> has to read <code>\_podman\_wrapper</code> instead\; the template the role ships is updated\. \([\#24](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/24)\)
* Require <code>containers\.podman</code> 1\.17\.0 or later\; install it with <code>ansible\-galaxy collection install \'containers\.podman\:\>\=1\.17\.0\'</code> before upgrading\. \([\#25](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/25)\)
* Run each <code>podman\_containers</code> entry on a Quadlet unit\, <code>\<name\>\.service</code>\, wherever Podman is 4\.4 or later and systemd manages the services\, in place of the <code>container\-\<name\>\.service</code> that <code>podman generate systemd</code> wrote\; the next run retires the generated units and removes their containers\, so anything a container wrote outside a volume is lost\: move it to a volume before upgrading\. A unit or a check that refers to <code>container\-\<name\></code> has to name <code>\<name\></code> instead\. Debian 11 and 12 and Ubuntu 22\.04 keep the generated units\. \([\#20](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/20)\)

<a id="bugfixes-6"></a>
### Bugfixes

* A dry run no longer reports a pull of a <code>podman\_images</code> entry the host already holds\; it still reports one the host does not hold yet\. \([\#55](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/55)\)
* Below Podman 4\.4\, honour the <code>state</code> of an enabled container \: <code>absent</code> now stops and disables its generated unit\, then removes it with the container\, where the container was kept and started again \; <code>stopped</code> leaves the unit stopped and enabled\. An entry left at <code>absent</code> by mistake now loses its container\. \([\#52](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/52)\)
* Enable the unit of a container under the <code>generate\_systemd</code> separator and <code>container\_prefix</code> it was generated with\. \([\#25](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/25)\)
* Merge the <code>containers\.conf</code>\, <code>storage\.conf</code> and <code>libpod\.conf</code> settings of a user into the distribution\'s\, instead of replacing a whole table as soon as the user names it\. A <code>null</code> removes a setting\. \([\#16](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/16)\)
* On Gentoo\, build <code>nftables</code> with its <code>json</code> USE flag\, so that rootful containers on a bridge network start\.
* On Gentoo\, write the <code>graphroot</code> and <code>runroot</code> of <code>storage\.conf</code> only for Podman 5\, so that rootless users keep their own store with Podman 6\. \([\#35](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/35)\)
* On Podman 4\.4 and later\, pull each container\'s image before starting its Quadlet unit\, as the user the container runs as\, so that the first start no longer waits on the pull\, which Podman bounds to five minutes inside systemd\; <code>pull\: never</code> still pulls nothing\. \([\#54](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/54)\)
* Render the mirrors of a registry\, instead of failing on them\. \([\#23](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/23)\)
* Run a container without <code>run\_as</code> as the user the play runs as\, with the systemd instance\, the unit path\, the privilege escalation and the check for a service manager that follow\. \([\#26](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/26)\)
* Start <code>storage\.conf</code> from the paths Podman needs on the Debian family\, so that rootful Podman starts with a user\'s storage options\. \([\#28](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/28)\)
* Stop setting <code>packages</code>\, <code>sysctl</code> and the variables the role registered under bare names \(<code>result</code>\, <code>infos</code>\, <code>provisioned</code>\) in the play\, where they overrode a user\'s own\; the role\'s internal variables now all start with <code>\_podman\_</code>\. \([\#24](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/24)\)
* Write the configuration of Podman before installing its packages\, so that the store the Debian and Ubuntu packages create no longer refuses the driver <code>storage\.conf</code> names\. \([\#31](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/31)\)

<a id="v0-9-0"></a>
## v0\.9\.0

<a id="release-summary-9"></a>
### Release Summary

Stop converging gwerlas\.system\, and make wrappers run everywhere\.

<a id="minor-changes-5"></a>
### Minor Changes

* Configure the Portage USE flags of Podman on Gentoo\. \([\#8](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/8)\)
* Create the source of a bind mount that does not exist yet when a wrapper runs\, and give the wrapper script a shebang\.
* Refuse to mimic Docker when Docker is installed\. \([\#8](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/8)\)
* Require <code>gwerlas\.system</code> 0\.21\.1\. \([\#1](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/1)\)
* Support Debian 13 \(trixie\)\.

<a id="breaking-changes--porting-guide-4"></a>
### Breaking Changes / Porting Guide

* Stop converging <code>gwerlas\.system</code> as a dependency of the role\. \([\#2](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/2)\) The role still has to be installed\, since it provides the user management\, but a host that relied on this role to apply the whole system configuration has to converge <code>gwerlas\.system</code> itself\.

<a id="bugfixes-7"></a>
### Bugfixes

* Install <code>acl</code> when <code>podman\_users</code> names a user\, so that provisioning for a user other than the connecting one no longer fails\. \([\#6](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/6)\)
* Label the container store of a rootless user\, wherever its graphroot is\, so that containers can reach their entrypoint on SELinux hosts\. \([\#11](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/11)\)
* Load the facts whatever tag a run is limited to\, so that <code>\-\-tags wrappers</code> no longer fails\. \([\#22](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/22)\)
* Name EPEL\, instead of failing on a missing package\, when <code>podman\-compose</code> is not available on Enterprise Linux\. \([\#5](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/5)\)
* Pick the pull policy of the wrappers from the version of Podman\, so that they run on the Podman 3\.0 of Debian 11\. \([\#19](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/19)\)
* Read the <code>env\_patterns</code> of a wrapper as regular expressions\, as <code>grep</code> does\.
* Reload the unit files only when a unit was written\, so that a run that changes nothing reports no change\. \([\#7](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/7)\)
* Render <code>storage\.conf</code> instead of failing on an undefined variable\, and no longer write an empty <code>\[storage\]</code> table\. \([\#12](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/12)\)
* Set <code>podman\_version</code> on the run that installs Podman\. \([\#21](https\://gitlab\.com/yoanncolin/ansible/roles/podman/\-/issues/21)\)
* Skip an option of a wrapper whose value is null\, instead of emitting a bare flag that swallowed the next option\.

<a id="v0-8-0"></a>
## v0\.8\.0

<a id="release-summary-10"></a>
### Release Summary

Slim down the role and modernize facts access\.

<a id="minor-changes-6"></a>
### Minor Changes

* On Gentoo\, install <code>podman\-compose</code> and use <code>nftables</code> as the default firewall driver\.
* Write a static header\, <code>Ansible managed \- do not edit</code>\, in the generated files\, so that they no longer change from one run to the next\.

<a id="breaking-changes--porting-guide-5"></a>
### Breaking Changes / Porting Guide

* Mount the Podman socket on <code>/run/podman/podman\.sock</code>\, instead of <code>/run/docker\.sock</code>\, in the containers of the wrappers that need it\.
* Stop loading the <code>ip\_tables</code> and <code>tun</code> kernel modules\, stop writing the Portage USE flags of iptables\, and stop refusing to mimic Docker when Docker is installed\.

<a id="v0-7-1"></a>
## v0\.7\.1

<a id="release-summary-11"></a>
### Release Summary

Set DBUS environment variable on service management\.

<a id="bugfixes-8"></a>
### Bugfixes

* Set <code>DBUS\_SESSION\_BUS\_ADDRESS</code> when managing the systemd service of a rootless container\.

<a id="v0-7-0"></a>
## v0\.7\.0

<a id="release-summary-12"></a>
### Release Summary

Rewrite image provisioning\.

<a id="minor-changes-7"></a>
### Minor Changes

* Declare Enterprise Linux 10 and Gentoo among the supported platforms\.
* Provision images on their own with <code>podman\_images</code>\.

<a id="v0-6-0"></a>
## v0\.6\.0

<a id="release-summary-13"></a>
### Release Summary

Enable podman login on image pull\.

<a id="minor-changes-8"></a>
### Minor Changes

* Log in to a registry when pulling the image of a container\, with the <code>username</code> and <code>password</code> keys of a <code>podman\_containers</code> entry\.

<a id="v0-5-2"></a>
## v0\.5\.2

<a id="release-summary-14"></a>
### Release Summary

Retry images downloads on network failures\.

<a id="minor-changes-9"></a>
### Minor Changes

* Run the package installation and the user management alone with the <code>packages</code> and <code>users</code> tags\.

<a id="bugfixes-9"></a>
### Bugfixes

* Retry the download of the images on network failures\.

<a id="v0-5-1"></a>
## v0\.5\.1

<a id="release-summary-15"></a>
### Release Summary

Fix the check mode\.

<a id="bugfixes-10"></a>
### Bugfixes

* Run the Podman and Docker version probes in check mode too\, so that <code>\-\-check</code> no longer fails on them\.

<a id="v0-5-0"></a>
## v0\.5\.0

<a id="release-summary-16"></a>
### Release Summary

Add resources provisioning\.

<a id="minor-changes-10"></a>
### Minor Changes

* Provide the <code>podman\_version</code> and <code>podman\_packages</code> facts without changing the node\, with <code>tasks\_from facts</code>\.
* Provision networks \(<code>podman\_networks</code>\) and containers \(<code>podman\_containers</code>\)\, the latter as systemd services\.
* Run the provisioning alone with the <code>provision</code> tag\.

<a id="breaking-changes--porting-guide-6"></a>
### Breaking Changes / Porting Guide

* The <code>podman\_current\_version</code> fact is now <code>podman\_version</code>\.

<a id="v0-4-1"></a>
## v0\.4\.1

<a id="release-summary-17"></a>
### Release Summary

Fix system users\' home dir permissions\.

<a id="bugfixes-11"></a>
### Bugfixes

* Fix the permissions of the home directory of system users\.

<a id="v0-4-0"></a>
## v0\.4\.0

<a id="release-summary-18"></a>
### Release Summary

Fix system users management\.

<a id="minor-changes-11"></a>
### Minor Changes

* Create the users of <code>podman\_users</code> that do not exist yet through the <code>gwerlas\.system</code> role\, unless <code>podman\_create\_missing\_users</code> is <code>false</code>\.
* Run the rootless tasks alone with <code>tasks\_from rootless</code>\.

<a id="breaking-changes--porting-guide-7"></a>
### Breaking Changes / Porting Guide

* <code>podman\_users</code> is now a list of objects with a <code>name</code> and optional <code>home</code>\, <code>uid</code>\, <code>subuid\_starts</code>\, <code>subuid\_length</code>\, <code>subgid\_starts</code> and <code>subgid\_length</code> keys\, instead of a list of login names\.

<a id="bugfixes-12"></a>
### Bugfixes

* Fix the management of the users of <code>podman\_users</code>\, their home directory and their subordinate user and group ID ranges\.

<a id="v0-3-3"></a>
## v0\.3\.3

<a id="release-summary-19"></a>
### Release Summary

Flush handlers on subuid modification\.

<a id="bugfixes-13"></a>
### Bugfixes

* Migrate Podman\'s system right after a change of the subordinate user or group IDs\, so that the change takes effect during the run\.

<a id="v0-3-2"></a>
## v0\.3\.2

<a id="release-summary-20"></a>
### Release Summary

Retry packages installation on network failures\.

<a id="bugfixes-14"></a>
### Bugfixes

* Retry the installation of the packages on network failures \(<code>podman\_retries</code>\)\.

<a id="v0-3-1"></a>
## v0\.3\.1

<a id="release-summary-21"></a>
### Release Summary

Fix module kernel loading\.

<a id="bugfixes-15"></a>
### Bugfixes

* Load the <code>ip\_tables</code> kernel module persistently and\, on Gentoo\, build iptables with its <code>nftables</code> USE flag\.

<a id="v0-3-0"></a>
## v0\.3\.0

<a id="release-summary-22"></a>
### Release Summary

Add wrappers\.

<a id="minor-changes-12"></a>
### Minor Changes

* Install wrappers that run a command in a container through Podman \(<code>podman\_wrappers</code>\, <code>podman\_wrappers\_path</code>\, <code>podman\_wrappers\_values</code>\)\.

<a id="v0-2-0"></a>
## v0\.2\.0

<a id="release-summary-23"></a>
### Release Summary

Add Gentoo support\.

<a id="minor-changes-13"></a>
### Minor Changes

* Support Gentoo\.

<a id="breaking-changes--porting-guide-8"></a>
### Breaking Changes / Porting Guide

* Require Ansible 2\.10 or later\.

<a id="v0-1-0"></a>
## v0\.1\.0

<a id="release-summary-24"></a>
### Release Summary

Initial version\.

<a id="minor-changes-14"></a>
### Minor Changes

* Install Podman\, with the Compose and Toolbox packages on request \(<code>podman\_compose\_install</code>\, <code>podman\_toolbox\_install</code>\)\.
* Make Podman a drop\-in replacement for Docker with <code>podman\_mimic\_docker</code>\.
* Set up Podman in rootless mode for the users of <code>podman\_users</code>\.
* Write <code>/etc/containers/containers\.conf</code>\, <code>registries\.conf</code>\, <code>storage\.conf</code> and <code>libpod\.conf</code> from the <code>podman\_containers\_config</code>\, <code>podman\_registries\_config</code>\, <code>podman\_storage\_config</code> and <code>podman\_libpod\_config</code> dictionaries\, and leave the distribution\'s files alone when none is set\.
