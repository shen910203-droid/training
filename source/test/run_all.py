# 一次跑完所有測試：python source/test/run_all.py（cloud.py 需要 Node.js，沒裝會跳過）
import subprocess, sys, os, shutil, re
T = os.path.dirname(os.path.abspath(__file__))
tests = ['newfeat', 'sim', 'func', 'pr', 'cycle', 'scroll', 'food', 'supp', 'legpress', 'offline', 'cloud']
bad = []
for t in tests:
    if t == 'cloud' and not shutil.which('node'): print('== cloud：沒有 Node.js，跳過'); continue
    r = subprocess.run([sys.executable, os.path.join(T, t + '.py')], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=T, timeout=900)
    out = r.stdout + r.stderr
    fails = re.findall(r'^FAILS (.*)$', out, re.M)
    ok = r.returncode == 0 and fails and fails[-1].strip() == '[]'
    print('==', t, 'OK' if ok else '有問題'); 
    if not ok: bad.append(t); print(out[-1500:])
print('\n全部通過' if not bad else '\n有問題：' + '、'.join(bad))
