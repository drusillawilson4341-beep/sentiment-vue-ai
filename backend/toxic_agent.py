#!/usr/bin/env python3
"""
电影评论差评检测器（FastAPI 服务版）
原始逻辑保持不变，外加 /judge /judge/batch /results /run-all 四个接口。

端口: 8766
"""

import json
import re
import os
import sys
import time
import asyncio
from typing import Optional
from pathlib import Path

from openai import OpenAI
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ============================================================
# 配置
# ============================================================

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
FAST_MODEL = "deepseek-chat"

BASE_DIR   = Path(__file__).parent
DATA_FILE  = BASE_DIR / "data" / "comment_2.json"
RESULT_DIR = BASE_DIR / "results"
RESULT_DIR.mkdir(exist_ok=True)
RESULT_FILE = RESULT_DIR / "labeled_reviews.json"

# ============================================================
# 差评检测核心（原 toxic_agent.py 逻辑，原样保留）
# ============================================================

class ReviewJudge:
    """电影评论差评判定器（规则 + DeepSeek 双引擎）"""

    def __init__(self):
        if not DEEPSEEK_API_KEY:
            raise RuntimeError("DEEPSEEK_API_KEY 未设置，请检查 ~/.hermes/.env")
        self.client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)

    def judge(self, text: str, user_id: str = "unknown",
              product: str = "未知电影") -> dict:
        rule_result = self._rule_check(text)
        ai_result   = self._ai_judge(text)

        if ai_result["is_negative"] and rule_result["is_negative"]:
            is_negative = True
            confidence  = min(1.0, max(ai_result["confidence"], rule_result["confidence"]) + 0.05)
            source      = "rule+ai"
        elif ai_result["is_negative"]:
            is_negative = True
            confidence  = ai_result["confidence"]
            source      = "ai"
        elif rule_result["is_negative"] and rule_result["confidence"] >= 0.75:
            is_negative = True
            confidence  = rule_result["confidence"] * 0.7
            source      = "rule"
        else:
            is_negative = False
            source      = "ai"
            confidence  = ai_result.get("confidence", 0.0) if not ai_result["is_negative"] else 0.0

        return {
            "text":        text,
            "user":        user_id,
            "product":     product,
            "label":       "差评" if is_negative else "非差评",
            "is_negative": is_negative,
            "confidence":  round(confidence, 2),
            "source":      source,
            "reasons":     list(set(rule_result["reasons"] + ai_result["reasons"])),
        }

    def _rule_check(self, text: str) -> dict:
        strong_negative = [
            "难看","烂片","垃圾","无聊","失望","不值","浪费时间","浪费钱",
            "很差","好烂","太烂","真烂","烂透","烂出","稀烂","垃圾片",
            "后悔","别去","别看","劝退","避雷","快跑","上当","骗钱",
            "恶心","生理不适","坐牢","煎熬","如坐针毡","难以忍受",
        ]
        medium_negative = [
            "不好看","一般","不行","不行啊","不太行","不咋样","不怎么样",
            "没意思","莫名其妙","不知所云","故弄玄虚","尴尬","尬",
            "冗长","沉闷","拖沓","节奏慢","逻辑不通","bug","漏洞",
            "假","悬浮","做作","浮夸","生硬","刻意","油腻","自恋",
        ]
        positive_signals = [
            "好看","精彩","不错","推荐","值得","好片","佳作","经典",
            "喜欢","满意","好评","优秀","出色","震撼","感动",
        ]

        found_strong   = [w for w in strong_negative  if w in text]
        found_medium   = [w for w in medium_negative  if w in text]
        found_positive = [w for w in positive_signals if w in text]

        reasons, is_negative, confidence = [], False, 0.0

        if found_strong:
            is_negative = True
            confidence  = 0.7 + min(len(found_strong) * 0.05, 0.25)
            reasons.append(f"检测到强烈差评词: {found_strong}")

        if found_medium and not found_positive:
            is_negative = True
            confidence  = max(confidence, 0.55 + min(len(found_medium) * 0.03, 0.15))
            reasons.append(f"检测到差评倾向词: {found_medium}")

        if found_positive and is_negative:
            if len(found_positive) >= len(found_strong) + len(found_medium):
                is_negative = False
                confidence  = 0.1
                reasons.append(f"正面词较多，抵消差评判断: {found_positive}")
            else:
                confidence = max(0.3, confidence - 0.2)
                reasons.append(f"同时有正面词: {found_positive}")

        return {"is_negative": is_negative, "confidence": confidence, "reasons": reasons}

    def _ai_judge(self, text: str) -> dict:
        prompt = f"""你是一个电影评论分析专家。判断以下评论是否为"差评"（负面评价）。

判断标准：
- 差评：对电影表达不满、批评、失望，指出缺点或问题
- 非差评：好评、中性评价、询问信息、无关内容
- 注意：即使是礼貌的批评也属于差评；带有具体论据的批评也是差评

评论内容：{text}

请输出 JSON 格式（不要其他文字）：
{{
  "is_negative": true/false,
  "confidence": 0.0-1.0,
  "reasons": ["理由1", "理由2"]
}}
"""
        try:
            resp = self.client.chat.completions.create(
                model=FAST_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=500,
            )
            content = resp.choices[0].message.content
            m = re.search(r'\{.*\}', content, re.DOTALL)
            if m:
                return json.loads(m.group())
        except Exception as e:
            return {"is_negative": False, "confidence": 0.0, "reasons": [f"AI判断失败: {e}"]}
        return {"is_negative": False, "confidence": 0.0, "reasons": ["AI无法解析"]}


def load_comments(file_path: str) -> list[dict]:
    """从 comment JSON 文件加载评论（原 toxic_agent.py 逻辑）"""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    cases = []
    raw_list = data.get("comments", data.get("extracted_comments", []))

    for entry in raw_list:
        platform = entry.get("platform", "未知平台")
        if "image_id" in entry:
            image_id = entry.get("image_id", "?")
            for sc in entry.get("comments", []):
                if isinstance(sc, dict):
                    user    = sc.get("user", sc.get("username", "匿名"))
                    content = sc.get("content", "")
                    product = f"{platform}(#{image_id})"
                elif isinstance(sc, str):
                    user, _, content = sc.partition(":")
                    user, content = user.strip(), content.strip() or sc.strip()
                    product = f"{platform}(#{image_id})"
                else:
                    continue
                if content.strip():
                    cases.append({"text": content, "user_id": user, "product": product})
        else:
            user    = entry.get("username", entry.get("user", "匿名"))
            content = entry.get("content", "")
            if content.strip():
                cases.append({"text": content, "user_id": user, "product": platform})
    return cases


# ============================================================
# FastAPI 服务
# ============================================================

app = FastAPI(title="差评检测 API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
)

_judge: Optional[ReviewJudge] = None
_run_state = {"running": False, "progress": 0, "total": 0, "done": False, "error": ""}


def get_judge() -> ReviewJudge:
    global _judge
    if _judge is None:
        _judge = ReviewJudge()
    return _judge


# ── Pydantic 模型 ──────────────────────────────────────────

class SingleReq(BaseModel):
    text:     str
    user_id:  str = "anonymous"
    product:  str = "未知电影"

class BatchReq(BaseModel):
    comments: list[SingleReq]


# ── 路由 ───────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "api_key_set": bool(DEEPSEEK_API_KEY)}


@app.post("/judge")
def judge_single(req: SingleReq):
    """单条评论判定"""
    try:
        return get_judge().judge(req.text, req.user_id, req.product)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/judge/batch")
def judge_batch(req: BatchReq):
    """批量评论判定（同步，适合 ≤20 条）"""
    judge = get_judge()
    results = []
    for c in req.comments[:20]:  # 限 20 条防超时
        try:
            results.append(judge.judge(c.text, c.user_id, c.product))
        except Exception as e:
            results.append({"text": c.text, "label": "判定失败", "error": str(e)})
    return {"results": results, "total": len(results)}


@app.get("/results")
def get_results():
    """返回上次全量分析结果"""
    if not RESULT_FILE.exists():
        raise HTTPException(status_code=404, detail="尚未运行全量分析，请先调用 POST /run-all")
    with open(RESULT_FILE, encoding="utf-8") as f:
        return json.load(f)


@app.get("/run-all/status")
def run_all_status():
    """查询全量分析进度"""
    return _run_state


@app.post("/run-all")
def run_all(background_tasks: BackgroundTasks):
    """后台触发全量分析（非阻塞）"""
    if _run_state["running"]:
        return {"message": "分析正在进行中", "state": _run_state}

    if not DATA_FILE.exists():
        raise HTTPException(status_code=404, detail=f"数据文件不存在: {DATA_FILE}")

    background_tasks.add_task(_run_all_task)
    return {"message": "全量分析已启动，通过 GET /run-all/status 查询进度"}


def _run_all_task():
    """后台全量分析任务"""
    _run_state.update({"running": True, "progress": 0, "total": 0, "done": False, "error": ""})
    try:
        cases = load_comments(str(DATA_FILE))
        _run_state["total"] = len(cases)
        judge  = get_judge()
        results, stats = [], {"差评": 0, "非差评": 0}
        t0 = time.time()

        for i, case in enumerate(cases):
            result = judge.judge(**case)
            results.append(result)
            stats[result["label"]] = stats.get(result["label"], 0) + 1
            _run_state["progress"] = i + 1

        with open(RESULT_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "summary": {
                    "total":    len(results),
                    "差评":     stats.get("差评", 0),
                    "非差评":   stats.get("非差评", 0),
                    "time_taken": f"{time.time()-t0:.1f}s",
                },
                "results": results,
            }, f, ensure_ascii=False, indent=2)

        _run_state.update({"running": False, "done": True})
    except Exception as e:
        _run_state.update({"running": False, "done": False, "error": str(e)})


# ============================================================
# 直接运行（兼容原 main() 用法）
# ============================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8766)
