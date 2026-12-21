# Test workspace reuse across host orders

Pass `hostname`, the SSM executor's `install_name` and one of these `mode` values:

- `two_calls`: `workspace_lay` writes `from_lay.txt`. After the first host order finishes, `workspace_check` reads the file using the same `workspace_id` and writes `from_assert.txt`.
- `isolation`: `workspace_check` runs in a fresh workspace. The check should fail because `from_lay.txt` is missing.
