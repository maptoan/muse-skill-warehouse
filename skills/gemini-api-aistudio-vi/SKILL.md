---
name: gemini-api-aistudio-vi
description: "Dùng khi viết/sửa/rà code gọi Gemini API bằng API key AI Studio trong dự án của người dùng: khởi tạo client google-genai/@google/genai, text/đa phương thức, streaming, JSON schema, function calling, embeddings, safety, đếm token, xử lý 429/quota và dùng key đúng dự án, không dùng chung
---

# Gemini API qua AI Studio (bản adapt thử)

> Nguồn: adapt từ `google/skills` `skills/cloud/gemini-api` v1.0.8, commit
> `51508b37`, Apache-2.0. Bản gốc là Gemini platform/Vertex AI (Enterprise);
> bản này **cắt** ADC, Vertex/Enterprise mode, billing GCP, service-account key,
> `gcloud`, `--quiet`, usage-attribution/telemetry tag, tuning, Live API, media
> generation và bảng model gốc. Chỉ giữ mẫu SDK dùng chung được với AI Studio.
> Chưa bật: chờ coordinator phân xử + 3 lần dùng thật đầu khử nhạy cảm, rà tay.

## Đường mặc định duy nhất

- Xác thực: **API key AI Studio** của đúng dự án. Không `enterprise=True/true`,
  không `GOOGLE_GENAI_USE_ENTERPRISE`, không project/location GCP, không ADC.
  Thấy các dấu hiệu đó trong code/cấu hình = dừng, báo lệch đường, không tự
  chuyển sang GCP và không tự bật billing.
- SDK: Python `google-genai`, TS/JS `@google/genai` (bản hợp nhất). Cấm SDK cũ
  `google-generativeai`, `google-cloud-aiplatform`/`vertexai`,
  `@google-cloud/vertexai`. Cài/nâng package là việc riêng, cần duyệt phạm vi;
  skill này không tự chạy package manager.
- Client nhận key từ biến môi trường/file bí mật của dự án phía server, ví dụ
  khái niệm: `genai.Client(api_key=<key từ env>)` (Python),
  `new GoogleGenAI({ apiKey: <key từ env> })` (TS). Không hard-code key,
  không đưa key xuống frontend/mobile bundle, không log key (kể cả một phần
  ngoài đuôi đã ghi sổ), không commit key.
- Model ID: **không chép bảng model của bản gốc làm sự thật** (bản gốc gắn
  Enterprise, model khả dụng/quota phía AI Studio khác). Lấy model ID từ cấu
  hình/tài liệu hiện hành của chính dự án; chưa chắc thì probe bằng key của dự
  án trong phạm vi đã duyệt hoặc hỏi người dùng, ghi rõ chưa kiểm chứng.

## Luật key của người dùng (bắt buộc)

1. Key tách riêng theo dự án, **tối đa 2 key/dự án**, không key dùng chung
   giữa hai dự án, không mượn key dự án khác khi quota cạn.
2. Quota cạn giữa test/vận hành: dùng key đúng dự án, không dùng chung
   probe trước khi dùng, ghi sổ cấp phát chỉ đuôi key + nơi lưu, gỡ khỏi dự
   trữ. Kho cạn hẳn mới đặt lịch chờ reset và báo người dùng.
3. File key riêng của dự án, quyền `600`; script dự án nào chỉ đọc file key
   của dự án đó. Không gom key nhiều dự án vào một file plaintext.
4. 429: phân biệt quota/phút, quota/ngày, model không khả dụng, key chết
   (400/401/403) trước khi đổi key/model; không retry mù vòng lặp, có trần
   lượt gọi + backoff ghi trong kế hoạch. Đếm cả lượt probe vào trần.

## Mẫu dùng giữ lại từ bản gốc

- Text/chat/streaming/async, đầu vào đa phương thức (bytes/Part), `count_tokens`
  và usage metadata để tính trần chi phí/quota trước lô lớn.
- Structured output: khai JSON schema, validate lại phía mình sau khi nhận;
  model trả JSON không đồng nghĩa đúng nghiệp vụ.
- Function calling: hàm phía mình tự thực thi, kiểm quyền + validate tham số
  như đầu vào không tin cậy; không để model tự quyết hành động ghi/xoá/gửi.
- Embeddings: ghi model + số chiều kèm dữ liệu; đổi model embedding = lập chỉ
  mục lại, không trộn vector khác model trong một kho.
- Safety: đặt ngưỡng có chủ đích theo dự án, xử lý `response.text is None`/
  finish reason bị chặn; không nới safety để "qua cổng" khi chưa có quyết định.
- Grounding/code execution/URL context/cache/batch: chỉ dùng khi dự án đã
  duyệt tính năng + chi phí/quota tương ứng; khả dụng phía AI Studio phải
  kiểm chứng riêng, không suy từ bản gốc Enterprise.

## Checklist rà trước khi giao (trial kiểm được)

- [ ] Không `enterprise`, ADC, `aiplatform`, project/location GCP, billing,
      service-account key, `gcloud`, `--quiet`, attribution tag trong diff.
- [ ] Key: đúng dự án, ≤2 key, không hard-code/frontend/log/commit, file `600`,
      sổ cấp phát chỉ đuôi key.
- [ ] SDK hợp nhất, không SDK deprecated; không tự cài package ngoài phạm vi.
- [ ] Model ID có nguồn của dự án/AI Studio, không chép bảng Enterprise.
- [ ] 429/401/403 có phân loại + trần retry/backoff; probe tính vào trần.
- [ ] JSON/function-call được validate phía mình; hành động ghi cần cổng riêng.
- [ ] Safety/finish-reason có đường xử lý, không nuốt lỗi thành rỗng.


---
Attribution: adapt từ google/skills (github.com/google/skills), commit 51508b37f2ee6562136e8a31a8fc980e194d832a, Apache License 2.0, holder Google LLC. Toàn văn: https://www.apache.org/licenses/LICENSE-2.0 — giữ NOTICE/attribution khi phân phối lại.
