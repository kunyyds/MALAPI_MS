# backend_fastapi/app/services/binary_analysis_service.py
import angr
import networkx as nx
from typing import Dict, List, Tuple, Optional, Any
import json
import hashlib
import tempfile
import os
from pathlib import Path
from sqlmodel import Session
import datetime

from app.models.attack_models import BinaryAnalysis, BinaryFunction, FunctionCall
from app.models.model_binary_analysis import AnalysisStatus


class BinaryAnalysisService:
    """二进制分析服务"""

    def __init__(self):
        self.supported_formats = [".exe", ".dll", ".sys"]

    def analyze_pe_call_graph(self, file_path: str, db: Session) -> BinaryAnalysis:
        """
        分析PE文件的函数调用图

        Args:
            file_path: PE文件路径
            db: 数据库会话

        Returns:
            BinaryAnalysis对象
        """
        # 1. 创建分析任务记录
        file_hash = self._calculate_file_hash(file_path)
        file_size = os.path.getsize(file_path)

        analysis = BinaryAnalysis(
            filename=os.path.basename(file_path),
            file_hash=file_hash,
            file_size=file_size,
            status=AnalysisStatus.PROCESSING,
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)

        try:
            # 2. 使用angr加载和分析
            project = angr.Project(file_path, auto_load_libs=False)

            # 3. 使用CFGFast进行快速控制流分析
            cfg = project.analyses.CFGFast()

            # 4. 提取函数调用图
            call_graph = self._extract_call_graph(cfg, project)

            # 5. 存储函数信息
            function_map = self._store_functions(call_graph, analysis.id, db)

            # 6. 存储调用关系
            self._store_call_relations(call_graph, function_map, analysis.id, db)

            # 7. 更新分析状态
            analysis.status = AnalysisStatus.COMPLETED
            analysis.completed_at = datetime.datetime.now()

        except Exception as e:
            analysis.status = AnalysisStatus.FAILED
            analysis.error_message = str(e)
            raise
        finally:
            db.commit()

        return analysis

    def _extract_call_graph(self, cfg, project) -> nx.DiGraph:
        """
        从CFG中提取函数调用图

        Args:
            cfg: angr的CFG对象
            project: angr项目对象

        Returns:
            networkx有向图，节点为函数，边为调用关系
        """
        call_graph = nx.DiGraph()

        # 遍历所有函数
        for func_addr, func in cfg.functions.items():
            func_name = self._get_function_name(project, func_addr)

            # 添加函数节点
            call_graph.add_node(
                func_addr,
                name=func_name,
                address=func_addr,
                size=func.size if hasattr(func, "size") else None,
            )

            # 获取函数的调用目标
            for block in func.blocks:
                for insn in block.capstone.insns:
                    # 检查是否为调用指令
                    if insn.mnemonic == "call":
                        # 尝试解析调用目标
                        target = self._resolve_call_target(insn, project)
                        if target:
                            call_graph.add_edge(func_addr, target)

        return call_graph

    def _get_function_name(self, project, address: int) -> str:
        """获取函数名称"""
        # 尝试从符号表中获取
        sym = project.loader.find_symbol(address)
        if sym:
            return sym.name

        # 尝试从导入/导出表中获取
        # 这里可以添加更多逻辑

        # 默认使用地址
        return f"sub_{address:08x}"

    def _resolve_call_target(self, instruction, project) -> Optional[int]:
        """解析调用目标地址"""
        # 这里需要根据指令类型解析目标地址
        # 简化版本：直接操作数
        if instruction.operands and len(instruction.operands) > 0:
            op = instruction.operands[0]
            if op.type == 1:  # 立即数
                return op.imm

        return None

    def _store_functions(
        self, call_graph: nx.DiGraph, analysis_id: int, db: Session
    ) -> Dict[int, BinaryFunction]:
        """存储函数信息到数据库"""
        function_map = {}

        for node, data in call_graph.nodes(data=True):
            func = BinaryFunction(
                analysis_id=analysis_id,
                function_name=data.get("name", f"func_{node:x}"),
                function_address=node,
                is_library=False,  # 需要进一步判断
                is_import=False,  # 需要进一步判断
                is_export=False,  # 需要进一步判断
                size=data.get("size"),
                call_count=call_graph.out_degree(node),
                called_count=call_graph.in_degree(node),
            )
            db.add(func)
            function_map[node] = func

        db.commit()
        return function_map

    def _store_call_relations(
        self,
        call_graph: nx.DiGraph,
        function_map: Dict[int, BinaryFunction],
        analysis_id: int,
        db: Session,
    ):
        """存储调用关系到数据库"""
        for caller, callee in call_graph.edges():
            if caller in function_map and callee in function_map:
                call = FunctionCall(
                    analysis_id=analysis_id,
                    caller_id=function_map[caller].id,
                    callee_id=function_map[callee].id,
                    call_type="direct",
                )
                db.add(call)

        db.commit()

    def _calculate_file_hash(self, file_path: str) -> str:
        """计算文件哈希"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def get_call_graph_data(self, analysis_id: int, db: Session) -> Dict[str, Any]:
        """获取调用图数据用于可视化"""
        analysis = db.get(BinaryAnalysis, analysis_id)
        if not analysis:
            raise ValueError(f"Analysis {analysis_id} not found")

        functions = (
            db.query(BinaryFunction)
            .filter(BinaryFunction.analysis_id == analysis_id)
            .all()
        )

        calls = (
            db.query(FunctionCall).filter(FunctionCall.analysis_id == analysis_id).all()
        )

        # 构建可视化数据
        nodes = []
        for func in functions:
            nodes.append(
                {
                    "id": func.id,
                    "label": func.function_name,
                    "address": f"0x{func.function_address:x}",
                    "size": func.size,
                    "callCount": func.call_count,
                    "calledCount": func.called_count,
                    "type": "library" if func.is_library else "user",
                }
            )

        edges = []
        for call in calls:
            edges.append(
                {
                    "source": call.caller_id,
                    "target": call.callee_id,
                    "type": call.call_type,
                }
            )

        return {
            "analysis": {
                "id": analysis.id,
                "filename": analysis.filename,
                "status": analysis.status,
                "createdAt": analysis.created_at.isoformat(),
            },
            "nodes": nodes,
            "edges": edges,
            "metadata": {
                "totalFunctions": len(nodes),
                "totalCalls": len(edges),
                "libraryFunctions": sum(1 for n in nodes if n["type"] == "library"),
                "userFunctions": sum(1 for n in nodes if n["type"] == "user"),
            },
        }
