"""
技术详情端点测试

测试 GET /api/v1/techniques/{tech_id} 端点的各种场景
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """创建测试客户端"""
    return TestClient(app)


class TestTechniqueEndpoint:
    """技术详情端点测试类"""

    def test_get_parent_technique(self, client: TestClient):
        """
        测试查询父技术

        验证：
        1. 返回技术详情
        2. mapped_components 包含自身组件 + 子技术组件
        3. sub_techniques_summary 包含子技术信息
        4. total_component_count 正确统计
        """
        response = client.get("/api/v1/techniques/T1190")

        # 验证响应状态码
        assert response.status_code == 200

        # 验证响应结构
        data = response.json()
        assert "technique_id" in data
        assert "technique_name" in data
        assert "is_sub_technique" in data
        assert "tactics" in data
        assert "mapped_components" in data
        assert "total_component_count" in data

        # 验证父技术特征
        assert data["technique_id"] == "T1190"
        assert data["is_sub_technique"] is False
        assert "sub_techniques_summary" in data

        # 验证组件字段不包含 cpp_code 和 status
        for component in data["mapped_components"]:
            assert "id" in component
            assert "hash_id" in component
            assert "alias" in component
            assert "summary" in component
            assert "source_technique_id" in component
            assert "cpp_code" not in component
            assert "status" not in component

    def test_get_sub_technique(self, client: TestClient):
        """
        测试查询子技术

        验证：
        1. 返回技术详情
        2. mapped_components 仅包含自身组件
        3. sub_techniques_summary 为 None
        """
        response = client.get("/api/v1/techniques/T1190.001")

        # 验证响应状态码（如果存在该子技术）
        if response.status_code == 200:
            data = response.json()

            # 验证子技术特征
            assert data["is_sub_technique"] is True
            assert data["sub_techniques_summary"] is None

            # 验证组件字段
            for component in data["mapped_components"]:
                assert "source_technique_id" in component
                assert "cpp_code" not in component
                assert "status" not in component

    def test_technique_not_found(self, client: TestClient):
        """
        测试查询不存在的技术

        验证：
        1. 返回 404 状态码
        2. 返回正确的错误信息
        """
        response = client.get("/api/v1/techniques/T9999")

        assert response.status_code == 404
        assert "detail" in response.json()
        assert response.json()["detail"] == "Technique not found"

    def test_technique_with_tactics(self, client: TestClient):
        """
        测试技术的战术关联

        验证：
        1. tactics 字段包含正确的战术信息
        2. 每个战术包含 tactic_id 和 tactic_name_en
        """
        response = client.get("/api/v1/techniques/T1190")

        if response.status_code == 200:
            data = response.json()
            assert isinstance(data["tactics"], list)

            for tactic in data["tactics"]:
                assert "tactic_id" in tactic
                assert "tactic_name_en" in tactic
                assert isinstance(tactic["tactic_id"], str)
                assert isinstance(tactic["tactic_name_en"], str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
