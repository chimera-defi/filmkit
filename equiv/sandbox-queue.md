cwd: /tmp
lane: devin
where: sandbox
paths: one_second :(exclude)*.mp4 :(exclude)*.mov :(exclude)*.m4v :(exclude)*.webm :(exclude)*.mkv :(exclude)*.avi :(exclude)*.wav :(exclude)*.mp3 :(exclude)*.flac :(exclude)*.ogg :(exclude)*.aac :(exclude)*.blend :(exclude)*.glb :(exclude)*.gltf :(exclude)*.psd :(exclude)*.tif :(exclude)*.tiff :(exclude)*.zip :(exclude)*.tar :(exclude)*.gz :(exclude)**/out/** :(exclude)out/** :(exclude)one_second/out/**
run: set -o pipefail; mkdir -p /tmp/pw && (cd /tmp/pw && npm i playwright >/dev/null 2>&1); export PW=/tmp/pw/node_modules/playwright; export CHROME="$(command -v google-chrome || true)"; [ -n "$CHROME" ] || { (cd /tmp/pw && npx playwright install --with-deps chromium) >/dev/null 2>&1; export CHROME="$(node -e "console.log(require('/tmp/pw/node_modules/playwright').chromium.executablePath())")"; }; (uv venv -q && uv pip install -q --python .venv/bin/python pillow numpy scipy requests) >/dev/null 2>&1 || true; export PATH="$PWD/.venv/bin:$PWD/bin:$PATH"; filmkit render one_second --preset draft --where host --jobs 2 --engine canvas
collect: one_second/out/draft/draft.mp4 one_second/out/draft/REPORT.md one_second/out/draft/checks.json
Render one_second (draft, default res) with the sandbox command above. Do not edit the film or add a render script; the queue is driven by `filmkit render --where sandbox`.
