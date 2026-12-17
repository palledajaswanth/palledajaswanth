# Setup
1. Edit `config.json` and replace every [PLACEHOLDER].
2. Create a public repository named exactly like your GitHub username.
3. Upload everything in this folder, including `.github/workflows/update.yml`
   (if the web upload skips it, use Add file > Create new file and type that path).
4. Settings > Actions > General > Workflow permissions: choose "Read and write".
5. Actions tab > Update profile card > Run workflow.
6. Upload `assets/avatar.jpg` in GitHub Settings > Profile. Set name, bio, location and links there:
   the left sidebar is GitHub's own and a README cannot change it.

Local preview: `pip install pillow`, `python build.py`, then open `preview.html`.
Note: `photo.jpg` will be public in the repository.
