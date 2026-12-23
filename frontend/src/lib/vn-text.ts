/**
 * Vietnamese Typography Helper — prevents awkward mid-word / orphan line breaks
 * across headings, cards, descriptions, and math prompts.
 *
 * Uses non-breaking spaces (\u00A0) inside Vietnamese compound words and number+unit
 * pairs so the browser wraps lines at natural clause boundaries instead of splitting
 * "nhẹ / nhàng", "số thập / phân", "Tỉ / số %", or "Lớp / 5".
 */

const NBSP = "\u00A0";

const COMPOUND_PHRASES: RegExp[] = [
  // Numbers + units / labels (never leave a lone number or unit on the next line)
  /\b(Lớp|Chương|Bài|Tập|Cấp|Phần|Bước|Dạng|Học kỳ)\s+(\d+)/gi,
  /\b(\d+(?:[.,–-]\d+)?)\s+(phút|câu|bài|chương|ngày|lần|tuần|giờ|giây|Sao|XP|điểm|ô|bạn|quyển|đồng|bộ|phần|cấp độ|lớp)\b/gi,
  /\b(Tỉ số)\s+%/gi,
  /\b(GDPT)\s+(2018)\b/gi,
  /\b(SGK)\s+(Toán|Tập)\s+(\d+)/gi,
  /\b(Toán)\s+(Lớp)\s+(\d+)/gi,
  /\b(Gấu Trúc)\s+(Pipo)\b/gi,
  /\b(Gia sư)\s+(Gấu Trúc|Pipo)\b/gi,
  /\b(Tư duy)\s+(HSG|Logic)\b/gi,
  /\b(vào)\s+(Lớp\s*\d+)/gi,

  // Multi-word Vietnamese math & pedagogy terms (longest first)
  /\b(số đo thời gian|chuyển động đều|tỉ số phần trăm|hình hộp chữ nhật|hình lập phương|hình học phẳng|bảng xếp hạng|sách giáo khoa|rương kho báu|nhiệm vụ ngày|quà thực tế|tính thuận tiện)\b/gi,
  /\b(số thập phân|phân số thập phân|hình tam giác|hình chữ nhật|hình vuông|hình thang|hình tròn|hình khối|thể tích|diện tích|chu vi|vận tốc|quãng đường|thời gian|đơn vị đo|phép tính|phép nhân|phép chia|phép cộng|phép trừ|tỉ số|phân số|hỗn số|phần trăm|số tự nhiên|ô trống|đáp án|bài toán|bài học|bài tập|lộ trình|chương trình|đề kiểm tra|bài kiểm tra|đề thi thử|đề thi|phòng thi|kiểm tra nhanh|kiểm tra định kỳ|tổng hợp|liên chương|cuối năm)\b/gi,
  /\b(nhẹ nhàng|bản chất|từng bước|trực quan|tương tác|mỗi ngày|cơ bản|nâng cao|thực hành|thực tế|bổ sung|đời sống|suy luận|phản xạ|tính toán|so sánh|sắp xếp|ghép cặp|đổi quà|Sao Vàng|Huy hiệu|Phụ huynh|Học sinh|Quản trị|học kỳ|tài khoản|mật khẩu|đăng nhập|đăng ký|miễn phí|cùng nhau|tiến bộ|kiến thức|động lực|gợi mở|thống nhất|riêng biệt)\b/gi,
];

/**
 * Replaces regular spaces inside Vietnamese compound words & number+unit pairs
 * with non-breaking spaces (\u00A0) for clean, readable line wrapping.
 */
export function formatVnText(input: string | null | undefined): string {
  let out = String(input ?? "");
  if (!out) return "";

  for (const pattern of COMPOUND_PHRASES) {
    out = out.replace(pattern, (match) => match.replace(/ /g, NBSP));
  }
  return out;
}

/**
 * Cleanly splits an exam title like "Đề thi tổng hợp 45 phút — Chuẩn Cuối năm Lớp 5"
 * into two semantic parts so each line is a complete, balanced phrase.
 */
export function splitExamTitle(title: string): { prefix: string | null; main: string } {
  const parts = String(title || "").split(/\s+[—–-]\s+/);
  if (parts.length >= 2) {
    return {
      prefix: formatVnText(parts[0].trim()),
      main: formatVnText(parts.slice(1).join(" — ").trim()),
    };
  }
  return { prefix: null, main: formatVnText(title) };
}
