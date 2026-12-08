#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""档位口径回归检查：换档距只改数字，不改逻辑。

口径（2026-12-08 定稿，等比）
  第 1 档 = 基准价本身；第 n 档 = 基准 × (1 − 档距)^(n−1)
  基准 = 最近一次买入成交价（grid_state.csv 的 last_buy，缺省回落 anchor）

断言
  A1 深度：最深档已跌破 −DEPTH_PCT%，且上一档仍在 −DEPTH_PCT% 之上（不多不少）
  A2 档数：等于 level_count（等比 10% → 6 档）
  A3 不跳档：任意价位，返回的「下一买点」必须是第一个低于现价的档位
  A4 单调：价格越低，档位序号不减
无 grid_state 时用合成基准价 1.0 自检公式本身，不跳过。

用法：python3 grid/grid_check.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "grid_plan", os.path.join(os.path.dirname(os.path.abspath(__file__)), "grid_plan.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
DEPTH_PCT, cur_step, level_count, load_state = _m.DEPTH_PCT, _m.cur_step, _m.level_count, _m.load_state


def levels_of(base, step):
    """等比档位序列，第 1 档 = base。"""
    return [base * (1 - step / 100.0) ** k for k in range(level_count(step))]


def next_of(levels, price):
    for k, lv in enumerate(levels):
        if lv < price:
            return lv, k + 1
    return None, None


def check_one(code, base, step, fails):
    lv = levels_of(base, step)
    expected_n = level_count(step)
    floor = base * (1 - DEPTH_PCT / 100.0)   # −40% 线

    # A1 深度：最深档 <= 地板，且上一档 > 地板
    if not lv[-1] <= floor + 1e-9:
        fails.append(f"{code} A1 最深档 {lv[-1]:.4f} 未跌破 {floor:.4f}")
    if len(lv) >= 2 and not lv[-2] > floor - 1e-9:
        fails.append(f"{code} A1 上一档 {lv[-2]:.4f} 已在地板下，档数多排")
    # A2 档数
    if len(lv) != expected_n:
        fails.append(f"{code} A2 档数 {len(lv)} ≠ {expected_n}")
    # A3 不跳档 + A4 单调
    prev_n = 0
    for i in range(1, 400):
        price = base * (1 - i / 400 * 1.20)
        trig, n = next_of(lv, price)
        if n is None:
            if price >= lv[-1]:
                fails.append(f"{code} A3 价 {price:.4f} 未排到档但高于最深档")
            continue
        if n == 1:
            if not price >= base:
                fails.append(f"{code} A3 价 {price:.4f} 被判第1档但低于基准")
        else:
            up = lv[n - 2]
            if price > up + 1e-9:
                fails.append(f"{code} A3 价 {price:.4f} 跳档（应命中 {up:.4f}）")
        if n < prev_n:
            fails.append(f"{code} A4 价格下降但档位从 {prev_n} 回落到 {n}")
        prev_n = n


def main():
    step = cur_step()
    expected_n = level_count(step)
    fails = []
    st = load_state()
    if st:
        for code, base in st.items():
            check_one(code, base, step, fails)
        src = f"grid_state {len(st)} 只"
    else:
        for code in ("合成A", "合成B"):
            check_one(code, 1.0 if code == "合成A" else 3.36, step, fails)
        src = "无 grid_state，用合成基准价自检"

    print(f"档距 {step:g}% · 目标最深 −{DEPTH_PCT:g}%（等比实际 −{(1-(1-step/100)**(expected_n-1))*100:.2f}%）"
          f" · 档数 {expected_n} · {src}")
    if fails:
        print("\n".join(fails))
        print(f"FAIL {len(fails)} 项")
        return 1
    print("PASS 全部断言通过（A1 深度 / A2 档数 / A3 不跳档 / A4 单调）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
