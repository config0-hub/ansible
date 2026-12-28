"""Workspace relay validation workflow for host-order workspace_id behavior."""


def _workspace_groups(workflow):
    return workflow.workspace_lay.name, workflow.workspace_check.name


def _add_workspace_lay(workflow, *, group, workspace_id):
    workflow.add_groups_to_host(
        display=True,
        human_description="Lay a marker file into the shared workspace",
        workspace_id=workspace_id,
        automation_phase="validation",
        hostname=workflow.hostname,
        install_name=workflow.install_name,
        groups=[group],
    )


def _add_workspace_check(workflow, *, group, workspace_id):
    workflow.add_groups_to_host(
        display=True,
        human_description="Assert the shared workspace contains the laid marker file",
        workspace_id=workspace_id,
        automation_phase="validation",
        hostname=workflow.hostname,
        install_name=workflow.install_name,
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


def run(workflowargs):
    workflow = newWorkflow(workflowargs)

    workflow.parse.add_required(key="hostname", types="str")
    # selects the ssm_ec2_exec_eventbridge install the host orders run through
    workflow.parse.add_required(key="install_name", types="str")
    workflow.parse.add_required(
        key="mode",
        types="str",
        choices=["two_calls", "isolation"],
    )

    workflow.add_execgroup("config0-hub:::ansible::workspace_lay", "workspace_lay")
    workflow.add_execgroup("config0-hub:::ansible::workspace_check", "workspace_check")

    workflow.init_variables()
    workflow.init_execgroups()

    lay_group, check_group = _workspace_groups(workflow)

    if workflow.mode == "two_calls":
        _run_two_calls(workflow, lay_group=lay_group, check_group=check_group)
    elif workflow.mode == "isolation":
        _run_isolation(workflow, check_group=check_group)
    else:
        raise ValueError(f"unsupported workspace relay mode: {workflow.mode!r}")

    return workflow.get_results()
