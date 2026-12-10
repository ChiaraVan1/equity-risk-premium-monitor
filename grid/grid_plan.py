#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""网格档位：按「冻结的买入价」+ 等比 10% 档位，算出"下一买点"。

数据来源
  基准价：data/grid_state.csv（code, name, anchor, etf_code）—— 主本在 fund-daily-report/config/grid_state.csv
         anchor = 本轮买入价（持仓取券商买入均价），冻结不动；做 T 与加仓都不改
  现价：data/etf_price.csv 最后一个交易日（不复权实际价，与券商成本同口径）

口径（2026-12-08 定稿，等比）
  第 1 档 = 基准价本身（已成交），第 n 档 = 基准 × (1 − 档距)^(n−1)，档距默认 10%
  → 相对基准 −10% / −19% / −27.1% / −34.4% / −40.95%
  基准冻结，档位是 anchor × 0.9^k 的固定阶梯，不随成交价滚动
"""

import os

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 仓库根（本文件在 grid/ 下）
STATE = os.path.join(BASE, "data", "grid_state.csv")
PRICE = os.path.join(BASE, "data", "etf_price.csv")
STEP = 10.0        # 东财条件单实设档距；可用 GRID_STEP 覆盖
DEPTH_PCT = 40.0   # 最深档 = 成本 −40%，跌破即用尽


def cur_step():
    return float(os.environ.get("GRID_STEP", STEP))


def level_count(step):
    """含第 1 档（基准价本身）的总档数。等比递减，直到跌破 −DEPTH_PCT%。"""
    r = 1 - step / 100.0
    target = 1 - DEPTH_PCT / 100.0
    n = 1
    while r ** n > target:
        n += 1
    return n + 1

_state_cache = None
_price_cache = None


def load_state():
    global _state_cache
    if _state_cache is not None:
        return _state_cache
    if not os.path.exists(STATE):
        _state_cache = {}
        return _state_cache
    try:
        df = pd.read_csv(STATE, dtype={"code": str})
        _state_cache = {
            str(r["code"]): float(r["anchor"])
            for _, r in df.iterrows()
            if pd.notna(r.get("anchor"))
        }
    except Exception:
        _state_cache = {}
    return _state_cache


def latest_prices():
    global _price_cache
    if _price_cache is not None:
        return _price_cache
    if not os.path.exists(PRICE):
        _price_cache = {}
        return _price_cache
    try:
        last = pd.read_csv(PRICE).iloc[-1]
        _price_cache = {k: float(v) for k, v in last.items() if k != "date" and pd.notna(v)}
    except Exception:
        _price_cache = {}
    return _price_cache


def price_of(code):
    """现价：ETF/指数取 data/etf_price.csv 最后一列值；个股不在该表，回退读 erp_{code}.csv 最后收盘价。"""
    p = latest_prices().get(str(code))
    if p:
        return p
    f = os.path.join(BASE, "data", f"erp_{code}.csv")
    if not os.path.exists(f):
        return None
    try:
        df = pd.read_csv(f).dropna(subset=["IndexClose"])
        return float(df["IndexClose"].iloc[-1]) if len(df) else None
    except Exception:
        return None


def next_buy_point(code, holding=False):
    """返回 (触发价, 第几档, 距现价百分比) 或 None。

    holding=True：锚＝券商买入均价，第 1 档（＝锚）已经成交，故从第 2 档起找，
    避免把已成交价再当作待买价（2026-12-10 定）。
    """
    anchor = load_state().get(str(code))
    price = price_of(code)
    if not anchor or not price:
        return None
    step = cur_step()
    for k in range(1 if holding else 0, level_count(step)):
        level = anchor * (1 - step / 100.0) ** k
        if level < price:
            return level, k + 1, (level / price - 1) * 100
    return None


def build_grid_inline(code, holding=False):
    """给决策仪表盘用的行内片段（接在该只判据行末尾），无锚时返回空串。"""
    anchor = load_state().get(str(code))
    if not anchor:
        return ""
    nxt = next_buy_point(code, holding=holding)
    if not nxt:
        return ""
    level, n, gap = nxt
    return f"锚 {anchor:.4f}（冻结） · 下一买点 {level:.4f}（第 {n} 档，还差 {abs(gap):.1f}%）"


def build_grid_block(code, holding=False):
    """兼容旧调用：行内片段 + 空行。"""
    frag = build_grid_inline(code, holding=holding)
    return frag + "\n\n" if frag else ""


if __name__ == "__main__":
    st = load_state()
    if not st:
        print("没有可用的成本数据（data/grid_state.csv）")
    for c in st:
        r = next_buy_point(c)
        if r:
            print(f"{c}: 下一买点 {r[0]:.4f}（第 {r[1]} 档，{r[2]:+.1f}%）")
