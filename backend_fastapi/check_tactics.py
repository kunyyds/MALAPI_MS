"""
检查 enterprise-attack.json 中的战术数据
"""
import json
import sys

def main():
    filepath = 'data/mitre/enterprise-attack.json'

    print(f"读取文件: {filepath}")
    print("=" * 60)

    with open(filepath, 'r', encoding='utf-8') as f:
        raw = json.load(f)

    objects = raw.get('objects', [])
    print(f"总对象数: {len(objects)}")

    # 提取所有战术
    tactics = []
    for obj in objects:
        if obj.get('type') == 'x-mitre-tactic':
            tactic_id = None
            for ref in obj.get('external_references', []):
                if ref.get('source_name') == 'mitre-attack':
                    tactic_id = ref.get('external_id')
                    break

            tactics.append({
                'id': obj.get('id'),
                'tactic_id': tactic_id,
                'name': obj.get('name'),
                'shortname': obj.get('x_mitre_shortname'),
            })

    print(f"\n战术总数: {len(tactics)}")
    print()
    print("战术列表:")
    print("-" * 60)

    for t in sorted(tactics, key=lambda x: x['tactic_id'] or ''):
        print(f"  {t['tactic_id']:10} | {t['name']:30} | {t['shortname']}")

    # 检查是否有 defense-evasion 或类似字段
    print("\n" + "=" * 60)
    print("检查 stealth / impair-defenses 相关字段:")

    for obj in objects[:20]:
        if obj.get('type') == 'x-mitre-tactic':
            name = obj.get('name', '')
            shortname = obj.get('x_mitre_shortname', '').lower()
            if 'evasion' in name.lower() or 'stealth' in name.lower() or 'impair' in name.lower():
                print(f"  发现: {name} ({shortname})")

if __name__ == "__main__":
    main()