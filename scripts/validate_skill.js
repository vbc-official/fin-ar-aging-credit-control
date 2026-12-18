#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
