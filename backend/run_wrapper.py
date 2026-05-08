#!/usr/bin/env python3
"""
启动器：从 ~/.hermes/.env 加载密钥，以 uvicorn 形式运行 toxic_agent FastAPI 服务。
原 run_wrapper.py 逻辑保留，启动方式由 subprocess 改为直接 uvicorn。
"""
import os, sys, subprocess
from pathlib import Path

# ── 加载 .env ────────────────────────────────────────────────
env_path = Path.home() / ".hermes" / ".env"
env_vars: dict[str, str] = {}

if env_path.exists():
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if v and v != "***" and len(v) > 5:
            env_vars[k] = v
else:
    print(f"[WARN] .env 文件不存在: {env_path}", file=sys.stderr)

merged = os.environ.copy()
merged.update(env_vars)
merged["DEEPSEEK_API_KEY"]  = env_vars.get("DEEPSEEK_API_KEY", "")
merged["DEEPSEEK_BASE_URL"] = env_vars.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

if not merged["DEEPSEEK_API_KEY"]:
    print("[ERROR] DEEPSEEK_API_KEY 未在 ~/.hermes/.env 中设置", file=sys.stderr)
    sys.exit(1)

# ── 选择 Python 解释器（优先 toxic-venv，回退系统 python3）─────
candidates = ["/tmp/toxic-venv/bin/python3", sys.executable]
python_bin = next((p for p in candidates if Path(p).exists()), sys.executable)

# ── 启动 uvicorn ─────────────────────────────────────────────
script = Path(__file__).parent / "toxic_agent.py"
port   = int(os.environ.get("BACKEND_PORT", "8766"))

print(f"[INFO] 启动差评检测 API  →  http://localhost:{port}")
print(f"[INFO] Python: {python_bin}")
print(f"[INFO] 脚本:   {script}")

proc = subprocess.run(
    [python_bin, "-m", "uvicorn", "toxic_agent:app",
     "--host", "0.0.0.0", "--port", str(port), "--reload"],
    env=merged,
    cwd=str(script.parent),
)
sys.exit(proc.returncode)
