"""Pinned optional sources. Only an explicit fetch command accesses the network."""
from dataclasses import dataclass
import os
import pathlib
import stat
import subprocess
from .. import env, safeio


def output_path(path):
    p = pathlib.Path(path).expanduser()
    resolved = p.resolve()
    entry = pathlib.Path(os.path.normpath(p.parent.resolve() / p.name))
    downloads = (pathlib.Path.home() / 'Downloads').resolve()
    if any(q == downloads or downloads in q.parents for q in (resolved, entry)):
        raise ValueError('choose an output outside Downloads')
    return resolved


@dataclass
class Source:
    name: str
    repo: str
    sha: str
    env: str

    def root(self):
        return pathlib.Path(os.environ.get(self.env) or
                            pathlib.Path.home() / '.cache' / 'filmkit' / self.name).expanduser().resolve()

    def _pinned(self, d):
        r = subprocess.run(['git', '-C', str(d), 'rev-parse', 'HEAD'], capture_output=True, text=True, env=env.clean_env())
        if r.returncode or r.stdout.strip() != self.sha:
            raise ValueError(f'{self.name}: not the pinned commit {self.sha}; use a fresh {self.env} cache')

    def _check_private(self, d):
        st = os.stat(d)
        if not d.is_dir() or st.st_uid != os.getuid() or stat.S_IMODE(st.st_mode) & 0o022:
            raise ValueError(f'{self.name}: cache {d} must be a directory owned by you and not writable by other users; choose a fresh {self.env}')

    def fetch(self):
        d = output_path(self.root())
        if d.exists():
            self._check_private(d)
        if not (d / '.git').exists():
            if d.exists() and any(d.iterdir()):
                raise ValueError(f'{self.name}: cache is not empty; choose a fresh {self.env}')
            d.mkdir(mode=0o700, parents=True, exist_ok=True)
            d.chmod(0o700)
            subprocess.run(['git', '-C', str(d), 'init', '-q'], check=True, env=env.clean_env())
            info = d / '.git' / 'info'
            info.mkdir(parents=True, exist_ok=True)
            (info / 'attributes').write_text('* -text -filter -ident -working-tree-encoding\n')
            for args in (['remote', 'add', 'origin', self.repo],
                         ['fetch', '-q', '--depth', '1', 'origin', self.sha],
                         ['-c', 'core.autocrlf=false', 'checkout', '-q', '--detach', 'FETCH_HEAD']):
                subprocess.run(['git', '-C', str(d), *args], check=True, env=env.clean_env())
        self._pinned(d)
        print(f'{d} at {self.sha}')
        return d

    def tree(self, files):
        d = self.root()
        if not (d / '.git').exists():
            raise ValueError(f'no {self.name} cache: run `filmkit image fetch {self.name}` first')
        self._check_private(d)
        self._pinned(d)
        for rel in files:
            p = d / rel
            r = subprocess.run(['git', '-C', str(d), 'show', f'{self.sha}:{rel}'], capture_output=True, env=env.clean_env())
            if r.returncode or not p.is_file() or p.is_symlink() or d not in p.resolve().parents:
                raise ValueError(f'{self.name}: missing pinned file {rel}')
            if p.read_bytes() != r.stdout:
                raise ValueError(f'{self.name}: modified pinned file {rel}; use a clean cache')
        return d

    def notice(self, source, out, used):
        p = out / 'NOTICE.md'
        heading = f'## {self.repo.removeprefix("https://github.com/")}\n'
        previous = p.read_text() if p.exists() and not p.is_symlink() else '# Image source notices\n'
        if heading in previous:
            return
        with safeio.atomic_replace(p) as tmp:
            tmp.write_text(previous.rstrip() + '\n\n' + heading + '\n' +
                           f'Repository: {self.repo}\n\nCommit: `{self.sha}`\n\n{used}\n\n' +
                           '```text\n' + (source / 'LICENSE').read_text().strip() + '\n```\n')
