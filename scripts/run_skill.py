#!/usr/bin/env python3
"""Python runner and input validator for fin-ar-aging-credit-control."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "231",
  "slug": "fin-ar-aging-credit-control",
  "title": "Quản trị tuổi nợ phải thu (AR Aging) và hạn mức tín dụng khách hàng",
  "description": "Thiết lập hệ thống phân tích tuổi nợ phải thu (AR Aging), chấm điểm tín dụng khách hàng B2B, cấp hạn mức công nợ và quy trình đôn đốc thu hồi nợ chuẩn hóa nhằm giảm ngày thu tiền bình quân (DSO) và hạn chế nợ xấu.",
  "category": "Tài chính Doanh nghiệp, Dòng tiền & Gọi vốn",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Sổ chi tiết công nợ TK 131",
      "detail": "Danh sách toàn bộ hóa đơn chưa thanh toán theo từng khách hàng, ngày xuất hóa đơn, ngày đáo hạn, số tiền còn lại."
    },
    {
      "field": "Doanh thu bán chịu (Credit Sales)",
      "detail": "Tổng doanh thu phát sinh theo hình thức công nợ trong kỳ (tháng/quý/năm) để tính DSO."
    },
    {
      "field": "Hồ sơ pháp lý & Tài chính khách hàng",
      "detail": "Giấy phép ĐKKD, lịch sử thanh toán 6-12 tháng gần nhất, quy mô và uy tín thanh toán của khách hàng."
    },
    {
      "field": "Chính sách bán hàng hiện hành",
      "detail": "Thời hạn nợ chuẩn (Net 15, Net 30, Net 45), điều kiện chiết khấu thanh toán sớm (nếu có)."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Lập báo cáo Phân tích tuổi nợ (AR Aging Report) chuẩn hóa",
      "actions": [
        "Phân nhóm toàn bộ dư nợ phải thu vào các giỏ tuổi nợ: Chưa đến hạn (Current), Quá hạn 1-30 ngày, 31-60 ngày, 61-90 ngày, >90 ngày.",
        "Tính tỷ trọng từng nhóm tuổi nợ và lập danh sách Top 10 khách hàng có số dư quá hạn lớn nhất."
      ]
    },
    {
      "stepTitle": "Đo lường hiệu quả thu nợ qua DSO và CEI",
      "actions": [
        "Tính Số ngày thu tiền bình quân (DSO) và Chỉ số hiệu quả thu hồi nợ (Collection Effectiveness Index - CEI) hằng tháng.",
        "Đối chiếu DSO thực tế với thời hạn nợ chuẩn trong hợp đồng để phát hiện độ trễ hệ thống."
      ]
    },
    {
      "stepTitle": "Xây dựng khung Chấm điểm & Cấp hạn mức tín dụng khách hàng",
      "actions": [
        "Phân hạng khách hàng (Hạng A, B, C, Rủi ro cao) dựa trên lịch sử trả nợ, thời gian hợp tác và năng lực tài chính.",
        "Gắn Hạn mức công nợ tối đa (Credit Limit) và Số ngày nợ tối đa (Credit Term) cho từng hạng, cài đặt cảnh báo chặn xuất hàng khi vượt hạn mức."
      ]
    },
    {
      "stepTitle": "Triển khai quy trình nhắc nợ và xử lý quá hạn đa cấp độ",
      "actions": [
        "Thiết lập lịch nhắc nợ tự động: trước hạn 3-5 ngày (nhắc nhẹ), quá hạn 1-15 ngày (Sales + Kế toán phối hợp), quá hạn 16-30 ngày (gửi đối chiếu công nợ & thông báo tạm ngưng giao hàng).",
        "Quá hạn >30-60 ngày: áp dụng tính lãi chậm trả theo hợp đồng, gửi thư yêu cầu thanh toán chính thức hoặc chuyển bộ phận pháp chế."
      ]
    },
    {
      "stepTitle": "Trích lập dự phòng nợ khó đòi và đối chiếu định kỳ",
      "actions": [
        "Thực hiện gửi Biên bản đối chiếu công nợ định kỳ hàng quý/năm để xác nhận tính pháp lý của khoản nợ (ngắt thời hiệu khởi kiện).",
        "Rà soát các khoản nợ quá hạn từ 6 tháng trở lên để trích lập dự phòng phải thu khó đòi theo đúng quy định Thông tư 48/2019/TT-BTC."
      ]
    }
  ],
  "rules": [
    "DSO (Days Sales Outstanding) = (Số dư Phải thu bình quân / Doanh thu bán chịu trong kỳ) x Số ngày trong kỳ.",
    "CEI (%) = [(Phải thu đầu kỳ + Doanh thu bán chịu - Tổng phải thu cuối kỳ) / (Phải thu đầu kỳ + Doanh thu bán chịu - Phải thu chưa đến hạn cuối kỳ)] x 100%.",
    "Mức trích lập dự phòng theo TT 48/2019/TT-BTC: Quá hạn 6 tháng đến <1 năm (30%), 1 đến <2 năm (50%), 2 đến <3 năm (70%), >=3 năm (100%)."
  ],
  "pitfalls": [
    "Không đối chiếu công nợ bằng văn bản định kỳ, đến khi tranh chấp mới phát hiện thiếu biên bản giao hàng hoặc mất thời hiệu khởi kiện.",
    "Cho phép Sales tiếp tục giao hàng mới cho khách đang có nợ quá hạn lâu ngày chỉ để chạy doanh số tháng.",
    "Ghi nhận sai ngày đáo hạn trên phần mềm kế toán (tính từ ngày giao hàng thay vì ngày xuất hóa đơn VAT theo thỏa thuận)."
  ],
  "checklist": [
    "Bảng Báo cáo tuổi nợ phải thu (AR Aging Dashboard) kèm chỉ số DSO và CEI theo tháng.",
    "Ma trận phân hạng tín dụng và hạn mức công nợ (Credit Policy Matrix) theo nhóm khách hàng.",
    "Quy trình nhắc nợ chuẩn 4 cấp độ (Dunning Process) và bộ mẫu email/công văn nhắc nợ.",
    "Bảng theo dõi trích lập dự phòng phải thu khó đòi và lịch gửi biên bản đối chiếu công nợ."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
