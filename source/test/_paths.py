# 測試共用路徑：不寫死任何電腦上的絕對路徑，Windows / Mac / Linux 都能跑
import os, sys
TEST = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(TEST))
SITE = REPO                                   # 網站根目錄（build.py 輸出的 index.html 在這）
OUTROOT = os.path.join(TEST, '_out')          # 截圖輸出（不進 git）
CODE_GS = os.path.join(REPO, 'source', 'server', 'Code.gs')
GAS_MOCK = os.path.join(TEST, 'gas', 'mock.js')
PY = sys.executable
def out(name):
    p = os.path.join(OUTROOT, name); os.makedirs(p, exist_ok=True); return p
