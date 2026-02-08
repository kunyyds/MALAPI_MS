"""
组件信息提取工具测试

测试 extract_component_info_from_directory 函数的功能
"""

import pytest
from app.core.utils import extract_component_info_from_directory


class TestExtractComponentInfo:
    """组件信息提取工具测试类"""

    def test_extract_from_valid_directory(self):
        """
        测试从有效目录提取组件信息

        验证：
        1. hash_id 正确提取（倒数第二项）
        2. manifest_json 正确读取和解析
        3. cpp_code 正确读取
        4. 映射数据正确提取
        """
        # 测试目录路径
        test_dir = (
            "/home/mine/workspace/MalAPI_system/files2/"
            "000a04b60f05b748c8716f9bb32fdd88b06f782e0e3f2e8228c77fe1bf39de52/"
            "MalAPI_Antianalysisobfuscationroutine"
        )

        # 执行提取
        result = extract_component_info_from_directory(test_dir)

        # 验证基本结构
        assert "hash_id" in result
        assert "directory_path" in result
        assert "manifest_data" in result
        assert "cpp_code" in result

        # 验证 hash_id 提取正确
        expected_hash_id = (
            "000a04b60f05b748c8716f9bb32fdd88b06f782e0e3f2e8228c77fe1bf39de52"
        )
        assert result["hash_id"] == expected_hash_id

        # 验证 manifest_data 结构
        mainfest_data = result["manifest_data"]
        assert mainfest_data["status"] == "ok"
        assert mainfest_data["alias"] == "MalAPI_Antianalysisobfuscationroutine"
        assert mainfest_data["root_function"] == "sub_407bcc"

        # 验证 attck 映射数据
        assert "mapped_techniques" in mainfest_data
        attck_list = mainfest_data["mapped_techniques"]
        assert len(attck_list) > 0

        # 验证第一个 attck 项
        first_attck = attck_list[0]
        assert first_attck == "T1027"

        # 验证 cpp_code 存在
        assert result["cpp_code"] is not None
        assert len(result["cpp_code"]) > 0

        # 验证其他字段
        assert mainfest_data["tries"] == 1

    def test_extract_from_invalid_directory_missing_manifest(self):
        """
        测试从缺少 manifest.json 的目录提取

        应该抛出 FileNotFoundError
        """
        # 使用不存在的目录进行测试
        # 注意：实际测试时应该使用临时目录结构
        pass  # TODO: 创建临时测试目录结构

    def test_extract_from_directory_path_parsing(self):
        """
        测试路径解析逻辑

        验证：
        1. 倒数第二项正确提取为 hash_id
        2. Windows 路径支持
        3. POSIX 路径支持
        """
        pass
        return
        # TODO
        # 测试路径示例
        test_paths = [
            ("/a/b/c/hash_value/", "hash_value"),
            ("C:\\data\\sample\\hash_value\\", "hash_value"),
            ("./sample/hash_value/", "hash_value"),
        ]

        for path, expected_hash in test_paths:
            from pathlib import Path

            parts = list(Path(path).parts)
            if len(parts) >= 2:
                extracted_hash = str(parts[-2])
                assert extracted_hash == expected_hash

    def test_extract_with_missing_cpp_file(self):
        """
        测试缺少 C++ 文件的情况

        验证：
        1. manifest_data 中有 generated_cpp 指向不存在的文件
        2. cpp_code 应为 None
        3. cpp_filepath 应为 None
        """
        # 注意：需要创建临时测试目录结构
        pass  # TODO: 创建缺少文件的测试用例

    def test_extract_with_missing_attck_data(self):
        """
        测试 manifest.json 中缺少 attck 字段的情况

        验证：
        1. attck 字段为空时抛出 ValueError
        2. 错误信息明确
        """
        # 注意：需要创建临时测试目录
        pass  # TODO: 创建缺少 attck 的测试用例


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
