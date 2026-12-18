# Quản trị tuổi nợ phải thu (AR Aging) và hạn mức tín dụng khách hàng

> **Nhóm chuyên môn:** Tài chính Doanh nghiệp, Dòng tiền & Gọi vốn | **Kho độc lập:** `vbc-official/fin-ar-aging-credit-control` | **Giấy phép:** MIT

Thiết lập hệ thống phân tích tuổi nợ phải thu (AR Aging), chấm điểm tín dụng khách hàng B2B, cấp hạn mức công nợ và quy trình đôn đốc thu hồi nợ chuẩn hóa nhằm giảm ngày thu tiền bình quân (DSO) và hạn chế nợ xấu.

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Quản trị tuổi nợ phải thu (AR Aging) và hạn mức tín dụng khách hàng** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Doanh nghiệp bán hàng B2B cho phép trả chậm và đang gặp tình trạng doanh thu tăng nhưng tiền mặt cạn kiệt vì bị khách hàng chiếm dụng vốn.
- Tỷ lệ nợ quá hạn trên 30-60 ngày tăng cao, thiếu quy trình nhắc nợ bài bản dẫn đến mất khách hàng hoặc phát sinh nợ khó đòi.
- Cần thiết lập chính sách cấp hạn mức công nợ minh bạch giữa phòng Kinh doanh (muốn bán) và phòng Tài chính (muốn an toàn).

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `fin-ar-aging-credit-control` để thực hiện: Quản trị tuổi nợ phải thu (AR Aging) và hạn mức tín dụng khách hàng."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Quản trị tuổi nợ phải thu (AR Aging) và hạn mức tín dụng khách hàng."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Quản trị tuổi nợ phải thu (AR Aging) và hạn mức tín dụng khách hàng."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Thông tư 200/2014/TT-BTC (TK 131 Phải thu khách hàng, TK 2293 Dự phòng phải thu khó đòi) và Thông tư 48/2019/TT-BTC về trích lập dự phòng nợ quá hạn.
- Bộ luật Dân sự 2015 và Luật Thương mại 2005 về nghĩa vụ thanh toán, lãi suất chậm trả và phạt vi phạm hợp đồng.
- Thông lệ quản trị rủi ro tín dụng thương mại (Trade Credit Management) và chỉ số DSO / CEI.

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Sổ chi tiết công nợ TK 131** | Danh sách toàn bộ hóa đơn chưa thanh toán theo từng khách hàng, ngày xuất hóa đơn, ngày đáo hạn, số tiền còn lại. |
| **Doanh thu bán chịu (Credit Sales)** | Tổng doanh thu phát sinh theo hình thức công nợ trong kỳ (tháng/quý/năm) để tính DSO. |
| **Hồ sơ pháp lý & Tài chính khách hàng** | Giấy phép ĐKKD, lịch sử thanh toán 6-12 tháng gần nhất, quy mô và uy tín thanh toán của khách hàng. |
| **Chính sách bán hàng hiện hành** | Thời hạn nợ chuẩn (Net 15, Net 30, Net 45), điều kiện chiết khấu thanh toán sớm (nếu có). |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Sổ chi tiết công nợ TK 131": "<Danh sách toàn bộ hóa đơn chưa thanh toán theo t>",
  "Doanh thu bán chịu (Credit Sales)": "<Tổng doanh thu phát sinh theo hình thức công nợ >",
  "Hồ sơ pháp lý & Tài chính khách hàng": "<Giấy phép ĐKKD, lịch sử thanh toán 6-12 tháng gầ>",
  "Chính sách bán hàng hiện hành": "<Thời hạn nợ chuẩn (Net 15, Net 30, Net 45), điều>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Lập báo cáo Phân tích tuổi nợ (AR Aging Report) chuẩn hóa
  - Phân nhóm toàn bộ dư nợ phải thu vào các giỏ tuổi nợ: Chưa đến hạn (Current), Quá hạn 1-30 ngày, 31-60 ngày, 61-90 ngày, >90 ngày.
  - Tính tỷ trọng từng nhóm tuổi nợ và lập danh sách Top 10 khách hàng có số dư quá hạn lớn nhất.

### Bước 2: Đo lường hiệu quả thu nợ qua DSO và CEI
  - Tính Số ngày thu tiền bình quân (DSO) và Chỉ số hiệu quả thu hồi nợ (Collection Effectiveness Index - CEI) hằng tháng.
  - Đối chiếu DSO thực tế với thời hạn nợ chuẩn trong hợp đồng để phát hiện độ trễ hệ thống.

### Bước 3: Xây dựng khung Chấm điểm & Cấp hạn mức tín dụng khách hàng
  - Phân hạng khách hàng (Hạng A, B, C, Rủi ro cao) dựa trên lịch sử trả nợ, thời gian hợp tác và năng lực tài chính.
  - Gắn Hạn mức công nợ tối đa (Credit Limit) và Số ngày nợ tối đa (Credit Term) cho từng hạng, cài đặt cảnh báo chặn xuất hàng khi vượt hạn mức.

### Bước 4: Triển khai quy trình nhắc nợ và xử lý quá hạn đa cấp độ
  - Thiết lập lịch nhắc nợ tự động: trước hạn 3-5 ngày (nhắc nhẹ), quá hạn 1-15 ngày (Sales + Kế toán phối hợp), quá hạn 16-30 ngày (gửi đối chiếu công nợ & thông báo tạm ngưng giao hàng).
  - Quá hạn >30-60 ngày: áp dụng tính lãi chậm trả theo hợp đồng, gửi thư yêu cầu thanh toán chính thức hoặc chuyển bộ phận pháp chế.

### Bước 5: Trích lập dự phòng nợ khó đòi và đối chiếu định kỳ
  - Thực hiện gửi Biên bản đối chiếu công nợ định kỳ hàng quý/năm để xác nhận tính pháp lý của khoản nợ (ngắt thời hiệu khởi kiện).
  - Rà soát các khoản nợ quá hạn từ 6 tháng trở lên để trích lập dự phòng phải thu khó đòi theo đúng quy định Thông tư 48/2019/TT-BTC.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- DSO (Days Sales Outstanding) = (Số dư Phải thu bình quân / Doanh thu bán chịu trong kỳ) x Số ngày trong kỳ.
- CEI (%) = [(Phải thu đầu kỳ + Doanh thu bán chịu - Tổng phải thu cuối kỳ) / (Phải thu đầu kỳ + Doanh thu bán chịu - Phải thu chưa đến hạn cuối kỳ)] x 100%.
- Mức trích lập dự phòng theo TT 48/2019/TT-BTC: Quá hạn 6 tháng đến <1 năm (30%), 1 đến <2 năm (50%), 2 đến <3 năm (70%), >=3 năm (100%).

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Không đối chiếu công nợ bằng văn bản định kỳ, đến khi tranh chấp mới phát hiện thiếu biên bản giao hàng hoặc mất thời hiệu khởi kiện.
- [!] Cho phép Sales tiếp tục giao hàng mới cho khách đang có nợ quá hạn lâu ngày chỉ để chạy doanh số tháng.
- [!] Ghi nhận sai ngày đáo hạn trên phần mềm kế toán (tính từ ngày giao hàng thay vì ngày xuất hóa đơn VAT theo thỏa thuận).

### Checklist đầu ra bắt buộc
- [ ] Bảng Báo cáo tuổi nợ phải thu (AR Aging Dashboard) kèm chỉ số DSO và CEI theo tháng.
- [ ] Ma trận phân hạng tín dụng và hạn mức công nợ (Credit Policy Matrix) theo nhóm khách hàng.
- [ ] Quy trình nhắc nợ chuẩn 4 cấp độ (Dunning Process) và bộ mẫu email/công văn nhắc nợ.
- [ ] Bảng theo dõi trích lập dự phòng phải thu khó đòi và lịch gửi biên bản đối chiếu công nợ.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/fin-ar-aging-credit-control.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\fin-ar-aging-credit-control` (Windows) hoặc `~/.gemini/config/plugins/fin-ar-aging-credit-control` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/fin-ar-aging-credit-control/` vào `.agents/skills/fin-ar-aging-credit-control` hoặc `.claude/skills/fin-ar-aging-credit-control`.

### Cấu trúc tệp trong Repository
```text
fin-ar-aging-credit-control/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/fin-ar-aging-credit-control/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
