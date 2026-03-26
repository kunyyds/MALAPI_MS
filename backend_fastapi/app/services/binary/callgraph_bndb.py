# -*- coding: utf-8 -*-
"""
callgraph_bndb
--------------
从 Binary Ninja BNDB 构建函数调用图的可复用模块（仅函数调用，不做 LLM/别名/IO）。
- 仅依赖 BN 的 call_sites + HLIL/MLIL/LLIL（含 SSA）多级回退；
- 提供面向对象的 CallGraphBuilder，支持 BFS 深度控制、外部 API 抽取；
- 不进行任何路径扫描/文件写入/打印（可选 debug）。

用法（示例在文件末尾的 docstring 中）。
"""

from __future__ import annotations
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict, deque

import sys

sys.path.append("/home/lili/tools/BinaryNinja/python")

import binaryninja as bn

from binaryninja.enums import (
    HighLevelILOperation as H,
    MediumLevelILOperation as M,
    LowLevelILOperation as L,
)


class CallGraph:
    """
    结果容器（纯数据结构）：
      - graph[caller] = [internal callee...]
      - parents[callee] = {caller...}
      - levels[func] = BFS 层级（root=0）
      - externs[caller] = [external api...]
    """

    def __init__(self):
        self.root: Optional[str] = None
        self.graph: Dict[str, List[str]] = {}
        self.parents: Dict[str, Set[str]] = defaultdict(set)
        self.levels: Dict[str, int] = {}
        self.externs: Dict[str, List[str]] = {}

    def to_dict(self) -> Dict:
        return {
            "root": self.root,
            "graph": self.graph,
            "parents": {k: sorted(list(v)) for k, v in self.parents.items()},
            "levels": self.levels,
            "externs": self.externs,
        }


class CallGraphBuilder:
    """
    从 BNDB（BinaryView）构建调用图的模块化构建器。
    - 你可以复用同一个 builder 多次 build 不同 root；
    - 不做任何文件 IO；不打印（除非 debug=True）。
    """

    def __init__(self, bv: "bn.BinaryView", *, debug: bool = False):
        self.bv = bv
        self.debug = debug

    # ---------- 公共 API ----------

    def build(
        self,
        root: str,
        *,
        max_depth: int = 8,
        max_funcs: int = 50000,
        include_externals: bool = True,
    ) -> CallGraph:
        """
        从 root 函数名开始，BFS 构建调用图（仅内部 sub_* 作为边；外部 API 进入 externs）。
        - max_depth: BFS 最大展开深度（root=0）
        - max_funcs: 防爆限制
        - include_externals: 是否抽取外部 API 名称
        """
        cg = CallGraph()
        cg.root = root
        cg.levels[root] = 0

        q = deque([root])
        visited: Set[str] = {root}
        seen = 0

        while q:
            cur = q.popleft()
            seen += 1
            if seen > max_funcs:
                if self.debug:
                    print(f"[CallGraphBuilder] Abort: hit max_funcs={max_funcs}")
                break

            depth = cg.levels[cur]
            if depth > max_depth:
                continue

            internals, externals = self._children_internal_external(cur)

            cg.graph[cur] = internals
            if include_externals:
                cg.externs[cur] = externals

            for callee in internals:
                cg.parents[callee].add(cur)
                if callee not in visited:
                    visited.add(callee)
                    cg.levels[callee] = depth + 1
                    q.append(callee)

            if self.debug:
                print(
                    f"[CallGraphBuilder] L{depth} {cur} -> "
                    f"{len(internals)} internal, {len(externals) if include_externals else 0} externs"
                )

        return cg

    # ---------- 内部：抽取调用关系（仅来自 BNDB） ----------

    def _bn_func_by_name(self, name: str):
        fs = self.bv.get_functions_by_name(name)
        return fs[0] if fs else None

    def _add_callee_from_addr(
        self,
        addr: Optional[int],
        caller_name: str,
        internal: Set[str],
        external: Set[str],
    ):
        if addr is None:
            return
        callee = self.bv.get_function_at(addr)
        if not callee or not callee.name:
            return
        nm = callee.name
        if nm == caller_name:
            return
        if nm.startswith("sub_"):
            internal.add(nm)
        else:
            external.add(nm)

    def _children_internal_external(self, fname: str) -> Tuple[List[str], List[str]]:
        """
        仅从 BNDB 解析 fname 的被调函数：
          1) f.call_sites；
          2) HLIL / HLIL_SSA；
          3) MLIL / MLIL_SSA；
          4) LLIL；
        返回 (internal_sub_names, external_api_names)
        """
        f = self._bn_func_by_name(fname)
        if not f:
            return [], []

        internal, external = set(), set()

        # 1) call_sites（最可靠）
        try:
            for cs in getattr(f, "call_sites", []):
                callee_func = None
                if hasattr(cs, "callee") and cs.callee:
                    callee_func = cs.callee
                elif hasattr(cs, "dest_addr"):
                    callee_func = self.bv.get_function_at(cs.dest_addr)
                elif hasattr(cs, "address"):
                    callee_func = self.bv.get_function_at(cs.address)
                if callee_func and callee_func.name and callee_func.name != fname:
                    nm = callee_func.name
                    if nm.startswith("sub_"):
                        internal.add(nm)
                    else:
                        external.add(nm)
        except Exception as e:
            if self.debug:
                print(f"[CallGraphBuilder] call_sites failed for {fname}: {e}")

        # 2) HLIL / HLIL_SSA
        self._extract_calls_from_hlil(f, fname, internal, external)
        # 3) MLIL / MLIL_SSA
        self._extract_calls_from_mlil(f, fname, internal, external)
        # 4) LLIL
        self._extract_calls_from_llil(f, fname, internal, external)

        return sorted(internal), sorted(external)

    # ---------- IL 级别解析 ----------

    def _extract_calls_from_hlil(
        self, f, caller_name, internal: Set[str], external: Set[str]
    ):
        hl = getattr(f, "hlil", None)
        if not hl:
            return
        # 普通 HLIL
        try:
            for il in getattr(hl, "instructions", []):
                op = getattr(il, "operation", None)
                if op in (H.HLIL_CALL, H.HLIL_TAILCALL):
                    tgt = getattr(il, "dest", None) or (
                        il.operands[0] if getattr(il, "operands", None) else None
                    )
                    addr = None
                    val = getattr(tgt, "value", None)
                    if hasattr(val, "is_constant") and val.is_constant:
                        addr = val.value
                    elif hasattr(tgt, "constant"):
                        addr = tgt.constant
                    self._add_callee_from_addr(addr, caller_name, internal, external)
        except Exception as e:
            if self.debug:
                print(f"[CallGraphBuilder] HLIL parse failed for {caller_name}: {e}")

        # HLIL SSA
        try:
            hssa = getattr(hl, "ssa_form", None)
            if hssa:
                for il in getattr(hssa, "instructions", []):
                    op = getattr(il, "operation", None)
                    if op in (H.HLIL_CALL_SSA, H.HLIL_TAILCALL_SSA):
                        tgt = getattr(il, "dest", None) or (
                            il.operands[0] if getattr(il, "operands", None) else None
                        )
                        addr = None
                        val = getattr(tgt, "value", None)
                        if hasattr(val, "is_constant") and val.is_constant:
                            addr = val.value
                        elif hasattr(tgt, "constant"):
                            addr = tgt.constant
                        self._add_callee_from_addr(
                            addr, caller_name, internal, external
                        )
        except Exception as e:
            if self.debug:
                print(
                    f"[CallGraphBuilder] HLIL SSA parse failed for {caller_name}: {e}"
                )

    def _extract_calls_from_mlil(
        self, f, caller_name, internal: Set[str], external: Set[str]
    ):
        ml = getattr(f, "mlil", None) or getattr(f, "medium_level_il", None)
        if not ml:
            return
        # 普通 MLIL
        try:
            for il in getattr(ml, "instructions", []):
                op = getattr(il, "operation", None)
                if op in (M.MLIL_CALL, M.MLIL_TAILCALL):
                    tgt = getattr(il, "dest", None)
                    addr = None
                    val = getattr(tgt, "value", None)
                    if hasattr(val, "is_constant") and val.is_constant:
                        addr = val.value
                    elif hasattr(tgt, "constant"):
                        addr = tgt.constant
                    self._add_callee_from_addr(addr, caller_name, internal, external)
        except Exception as e:
            if self.debug:
                print(f"[CallGraphBuilder] MLIL parse failed for {caller_name}: {e}")

        # MLIL SSA
        try:
            mssa = getattr(ml, "ssa_form", None)
            if mssa:
                for il in getattr(mssa, "instructions", []):
                    op = getattr(il, "operation", None)
                    if op in (M.MLIL_CALL_SSA, M.MLIL_TAILCALL_SSA):
                        tgt = getattr(il, "dest", None)
                        addr = None
                        val = getattr(tgt, "value", None)
                        if hasattr(val, "is_constant") and val.is_constant:
                            addr = val.value
                        elif hasattr(tgt, "constant"):
                            addr = tgt.constant
                        self._add_callee_from_addr(
                            addr, caller_name, internal, external
                        )
        except Exception as e:
            if self.debug:
                print(
                    f"[CallGraphBuilder] MLIL SSA parse failed for {caller_name}: {e}"
                )

    def _extract_calls_from_llil(
        self, f, caller_name, internal: Set[str], external: Set[str]
    ):
        ll = getattr(f, "llil", None) or getattr(f, "low_level_il", None)
        if not ll:
            return
        try:
            for il in getattr(ll, "instructions", []):
                op = getattr(il, "operation", None)
                if op in (L.LLIL_CALL, L.LLIL_TAILCALL):
                    tgt = getattr(il, "dest", None)
                    addr = getattr(tgt, "value", None) if tgt is not None else None
                    self._add_callee_from_addr(addr, caller_name, internal, external)
        except Exception as e:
            if self.debug:
                print(f"[CallGraphBuilder] LLIL parse failed for {caller_name}: {e}")
