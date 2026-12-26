#!/usr/bin/env python3
"""posle-vykladki.py <метка> – бой после vykladka-snimok.sh. Контрольные суммы считает сам сервер за ОДНО подключение ssh,
снаружи – только 5 страниц с паузой. 26.12.2026: сверка 174 файлов через curl в 4 потока – hoster.by закрыл наш адрес (и мак, и claude-vps)."""
import hashlib, pathlib, random, subprocess, sys, time
D = pathlib.Path.home() / '.cache/ev-minsk' / sys.argv[1]; H = pathlib.Path.home()
env = dict(l.strip().split('=', 1) for l in (H / '.config/hoster-by/dostup.env').read_text().splitlines() if '=' in l and not l.startswith('#'))
env = {k.replace('export ', ''): v.strip('"\'') for k, v in env.items()}
L = [x for x in (D / 'spisok.txt').read_text().split('\n') if x]
r = subprocess.run(['ssh', '-J', 'claude-vps', '-i', str(H / '.ssh/hoster_by_ed25519'), '-o', 'LogLevel=ERROR', '-o', 'ConnectTimeout=20', f"{env['SSH_LOGIN']}@{env['SSH_HOST']}",
                    'cd www/evolutioncarservice.com && xargs -d "\\n" md5sum; stat -c "права корня %a" .'], input='\n'.join(L), capture_output=True, text=True)
got = {l[34:]: l[:32] for l in r.stdout.splitlines() if len(l) > 34 and l[32:34] == '  '}
bad = [x for x in L if got.get(x) != hashlib.md5((D / 'nov' / x).read_bytes()).hexdigest()]
print('на сервере совпало', len(L) - len(bad), 'из', len(L), *bad[:10], [l for l in r.stdout.splitlines() if 'права' in l], r.stderr[:200])
P = [x for x in L if x.endswith('index.html')]; random.seed(1)
for p in ['index.html'] + random.sample(P, min(4, len(P))):
    k = subprocess.run(['curl', '-s', '-m', '20', '-o', '/dev/null', '-w', '%{http_code}', 'https://evolutioncarservice.com/' + p[:-10]], capture_output=True, text=True).stdout
    print(k, '/' + p[:-10]); bad += [p] * (k != '200'); time.sleep(2)
sys.exit(bool(bad))
