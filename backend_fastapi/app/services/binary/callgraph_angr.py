# -*- coding: utf-8 -*-
"""
callgraph_angr
--------------
从 angr Project/CFG 构建函数调用图的可复用模块（仅函数调用，不做 LLM/别名/IO）。
- 使用 CFGFast 进行静态控制流分析；
- 提供面向对象的 CallGraphBuilder，支持 BFS 深度控制、外部 API 抽取；
- 不进行任何路径扫描/文件写入/打印（可选 debug）。

用法（示例在文件末尾的 docstring 中）。
"""

from __future__ import annotations
from typing import Dict, List, Set, Optional
from collections import defaultdict, deque

import angr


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
    从 angr Project/CFG 构建调用图的模块化构建器。
    - 可以复用同一个 builder 多次 build 不同 root；
    - 不做任何文件 IO；不打印（除非 debug=True）。
    """

    def __init__(
        self,
        binary_path: str,
        *,
        auto_load_libs: bool = False,
        debug: bool = False,
    ):
        self.binary_path = binary_path
        self.debug = debug
        self._project: Optional[angr.Project] = None
        self._cfg: Optional[angr.analyses.cfg.cfg_base.CFGBase] = None

    def _ensure_cfg(self):
        if self._project is None:
            self._project = angr.Project(
                self.binary_path,
                load_options={"auto_load_libs": False},
            )
        if self._cfg is None:
            self._cfg = self._project.analyses.CFGFast()
        return self._cfg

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
        cfg = self._ensure_cfg()
        cg = CallGraph()
        cg.root = root

        root_func = self._get_function_by_name(root, cfg)
        if root_func is None:
            if self.debug:
                print(f"[CallGraphBuilder] Root function '{root}' not found")
            return cg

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

            internals, externals = self._children_internal_external(cur, cfg)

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

    def _get_function_by_name(
        self, name: str, cfg
    ) -> Optional["angr.knowledge_plugins.functions.function.Function"]:
        for func in cfg.kb.functions.values():
            if func.name == name:
                return func
        return None

    def _get_function_by_addr(
        self, addr: int, cfg
    ) -> Optional["angr.knowledge_plugins.functions.function.Function"]:
        if cfg.kb.functions.contains_addr(addr):
            return cfg.kb.functions[addr]
        return None

    def _is_internal_function(self, func) -> bool:
        if func is None:
            return False
        name = getattr(func, "name", None)
        if name is None:
            return False
        return name.startswith("sub_") or name.startswith("sym_")

    def _children_internal_external(
        self, fname: str, cfg
    ) -> tuple[List[str], List[str]]:
        """
        从 angr CFG 解析 fname 的被调函数。
        返回 (internal_sub_names, external_api_names)
        """
        func = self._get_function_by_name(fname, cfg)
        if func is None:
            return [], []

        internal, external = set(), set()

        try:
            call_sites = func.get_call_sites()
            for callsite_addr in call_sites:
                callee_addr = func.get_call_target(callsite_addr)
                if callee_addr is None:
                    continue
                callee_func = self._get_function_by_addr(callee_addr, cfg)
                if callee_func is None:
                    continue
                nm = callee_func.name
                if nm == fname:
                    continue
                if self._is_internal_function(callee_func):
                    internal.add(nm)
                else:
                    external.add(nm)
        except Exception as e:
            if self.debug:
                print(f"[CallGraphBuilder] call_sites failed for {fname}: {e}")

        return sorted(internal), sorted(external)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python callgraph_angr.py <binary_path> [root_function]")
        sys.exit(1)

    binary_path = sys.argv[1]
    root_func = sys.argv[2] if len(sys.argv) > 2 else "main"

    builder = CallGraphBuilder(binary_path, debug=True)
    cg = builder.build(root_func, max_depth=5)

    root_name = cg.root or root_func
    print(f"\n=== CallGraph from '{root_name}' ===")
    print(f"Total functions: {len(cg.levels)}")
    print(f"Max depth reached: {max(cg.levels.values()) if cg.levels else 0}")
    print(f"\nRoot: {root_name}")
    print(f"Direct callers: {cg.parents.get(root_name, set())}")
    print(f"Direct callees (internal): {cg.graph.get(root_name, [])}")
    print(f"External APIs called: {cg.externs.get(root_name, [])}")

    print(cg.to_dict())
