"""Workspace relay validation workflow for host-order workspace_id behavior."""


def _workspace_groups(workflow):
    return workflow.execgroups.workspace_lay.name, workflow.execgroups.workspace_check.name


def _add_workspace_lay(workflow, *, group, workspace_id):
    workflow.add_groups_to_host(
        display=True,
        human_description="Lay a marker file into the shared workspace",
        workspace_id=workspace_id,
        automation_phase="validation",
        hostname=workflow.vars.hostname,
        install_name=workflow.vars.install_name,
        groups=[group],
    )


def _add_workspace_check(workflow, *, group, workspace_id):
    workflow.add_groups_to_host(
        display=True,
        human_description="Assert the shared workspace contains the laid marker file",
        workspace_id=workspace_id,
        automation_phase="validation",
        hostname=workflow.vars.hostname,
        install_name=workflow.vars.install_name,
        groups=[group],
    )


def _run_two_calls(workflow, *, lay_group, check_group):
    workspace_id = workflow.random_id(size=10)

    workflow.set_parallel()
    _add_workspace_lay(workflow, group=lay_group, workspace_id=workspace_id)
    workflow.unset_parallel(wait_all=True)

    workflow.set_parallel()
    _add_workspace_check(workflow, group=check_group, workspace_id=workspace_id)
    workflow.unset_parallel(wait_all=True)


def _run_isolation(workflow, *, check_group):
    workflow.set_parallel()
    _add_workspace_check(
        workflow,
        group=check_group,
        workspace_id=workflow.random_id(size=10),
    )
    workflow.unset_parallel(wait_all=True)


def run(wf):
    wf.required("hostname", types="str")
    # selects the ssm_ec2_exec_eventbridge install the host orders run through
    wf.required("install_name", types="str")
    mode = wf.required("mode", types="str", choices=["two_calls", "isolation"])

    wf.add_execgroup("config0-hub:::ansible::workspace_lay", "workspace_lay")
    wf.add_execgroup("config0-hub:::ansible::workspace_check", "workspace_check")

    lay_group, check_group = _workspace_groups(wf)

    if mode == "two_calls":
        _run_two_calls(wf, lay_group=lay_group, check_group=check_group)
    elif mode == "isolation":
        _run_isolation(wf, check_group=check_group)
    else:
        raise ValueError(f"unsupported workspace relay mode: {mode!r}")
