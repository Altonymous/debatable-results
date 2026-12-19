# 0003 Install from the repository, as a plugin, with no package file

Date: 2026-12-19

## Context

Requirement R2: people on Claude.ai can install the skill in their organization. Requirement R3: the repository goes
public when ready, and that is how others install, so no package file is built.

The official documentation was read on 2026-12-19 before choosing a layout:

- Sync your organization's plugins from a repository: https://claude.com/docs/plugins/org-sync
- Manage plugins for your organization: https://claude.com/docs/plugins/admin
- Create a marketplace: https://code.claude.com/docs/en/plugins/create-marketplace
- Provision and manage skills for your organization:
  https://support.claude.com/en/articles/13119606-provision-and-manage-skills-for-your-organization

What they say:

- A repository installs directly only when it is a plugin marketplace: it has `.claude-plugin/marketplace.json`
  listing plugins and where each is. A bare skill folder in a repository does not install from a link.
- An organization owner can "Sync from GitHub", but on github.com the marketplace repository being synced must be
  private or internal. A public plugin source is accepted when the organization's own marketplace lists it, as a
  `github` source or a `git-subdir` source.
- A member can add a marketplace by its address from Customize > Plugins > Add, when the organization allows members to
  add their own.
- An owner can also upload a plugin zip, or a skill zip that contains SKILL.md.
- A plugin with a top-level `bin/` directory is rejected.

## Options considered

1. Build a `.skill` or zip package and publish it on tagged releases.
2. Make the repository a plugin marketplace with the plugin in a subfolder, and build nothing.
3. Put the plugin at the repository root.

## Choice

Option 2. The repository root holds `.claude-plugin/marketplace.json`; the plugin is `plugin/`, and that folder is
exactly what an installer receives. `scripts/install-unit` stands where a packaging check would: it validates both
manifests, refuses any file in `plugin/` that is not of an allowed kind, and prints a digest that changes only when the
contents do. `claude plugin validate` passed on the marketplace and on the plugin on 2026-12-19.

Option 3 was rejected because the whole repository, tests and harness included, would then ship as the plugin.

Once the repository is public, the ways to install are:

- A member adds the marketplace by the repository's address.
- An organization owner lists it in the organization's own private marketplace repository as
  `{ "source": "git-subdir", "url": "<owner>/<repository>", "path": "plugin" }`.
- An owner zips the `plugin/` folder and uploads it as a plugin.

## What was given up

- An owner cannot point "Sync from GitHub" straight at this repository once it is public; the documentation requires
  that repository to be private or internal. They go through their own marketplace or an upload.
- There is no single file to hand someone. If that turns out to matter, a later record can add a package built on
  tagged releases.
- None of the three install routes has been exercised end to end against a real organization. See the roadmap's known
  gaps.
