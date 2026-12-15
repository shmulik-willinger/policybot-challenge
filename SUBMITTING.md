# Submitting

You can hand this file to your coding agent. Two steps stay with you: choosing the three moments (step 2) and checking that no secret leaves your machine (step 3).

1. **Collect the transcripts** of every AI tool session you used for the challenge into `transcripts/`, one file per session, as complete as the tool can export. For Claude Code, the session files are under `~/.claude/projects/` in the folder named after this project's path. For other tools, use their own export.
2. **Fill in `transcripts/README.md`.** List the sessions, then point to the three moments that mattered most and say why, in your own words.
3. **Remove secrets.** Search the whole project, transcripts included, for API keys and tokens: strings that start with `sk-`, `hf_` or `Bearer `, and anything assigned to a name that contains `API_KEY`, `TOKEN` or `PASSWORD`. Replace each value with `[REDACTED]`. Remove anything about your employer or other projects that the transcripts picked up from your environment.
   Check the Git history and `.git/config` too. Deleting a file from the working tree leaves earlier commits intact. Revoke any exposed keys and remove sensitive content from the history before sharing it.

4. **Fill in `submission/submission.yaml`**: the email address you registered with, the models with their list prices and where you read them, your time log.
5. **Do the blind run** against your final version, then run the check:

   ```bash
   uv run python challenge/run_blind.py --base-url http://localhost:8000
   uv run python challenge/check_submission.py
   ```

6. **Commit**, so the git history is complete.
7. **Build the zip**, named `policybot-submission.zip`, from the project folder. Include `.git/`. Leave out:
   - `.env` and any file that holds a key
   - `.venv/`, `venv/`, `__pycache__/`, `.pytest_cache/`, `node_modules/`
   - model files: `*.gguf`, `*.safetensors`, `*.bin`, `*.pt`, `*.onnx`
   - indexes and caches your project rebuilds on start
   - `.DS_Store`, `.idea/`, `.vscode/`
8. **Check the zip.** List its contents, confirm nothing from step 7 slipped in, and note its size. If it is over 20 MB, something from that list is probably inside.
9. **[Upload your ZIP using the submission form](https://forms.gle/i73o9cZpFSVu3LJK6).** Sign in with the Google account you used to register. If you use another account, enter your registration email in the first field. Check that you selected the final `policybot-submission.zip` before submitting. You can edit your written answers afterwards, but you cannot replace the file.
