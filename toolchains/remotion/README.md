# Shared Remotion toolchain

This is the workspace's single Remotion package runtime. The shared package installation lives here and is managed by this directory's `package.json` and lock file. Legacy projects can keep a Windows junction to this folder for compatibility. Keep this shared runtime at a stable path, or set `REMOTION_RUNTIME_ROOT` when creating a tenant workspace.

Tenant projects link to this one package tree. They keep all brand and campaign files locally and do not run `npm install` individually. Upgrade or replace the shared installation once, after checking compatibility with the pinned versions in the boilerplate.

When the shared toolchain itself needs an install or upgrade, run `npm install` from this directory once. Do not run it from a tenant workspace, because tenant workspaces share this package tree through junctions.
