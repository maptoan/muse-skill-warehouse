---
name: dang-nhap-google-web-vi
description: "Dùng khi viết/sửa/rà đăng nhập Google trên web bằng Google Identity Services (GIS): nút Sign in with Google, One Tap/FedCM, callback hoặc login_uri, verify ID token ở backend, claim aud/hd/nonce/email_verified, CSP/COOP/Permissions-Policy, đăng xuất/revoke, lỗi popup/iframe. Không dùng cho gapi.auth2 cũ, OAuth lấy access token API Google, service account/IAM GCP, hay đăng nhập native Android/iOS."
---

# Đăng nhập Google trên web bằng GIS (bản adapt thử)

> Nguồn: adapt từ `google/skills` `skills/identity/sign-in-with-google-web`
> v1.0.2, commit `51508b37`, Apache-2.0. Giữ GIS/One Tap/FedCM, verify ID token
> backend, `hd`. Vá 3 chỗ bản gốc lỏng: nonce đã cấp thì bắt buộc khớp (bản gốc
> bỏ qua khi thiếu cookie), thêm `email_verified` + khoá người dùng theo `sub`,
> và `hd` chỉ khi thật sự khoá domain Workspace. Chưa bật: chờ coordinator
> phân xử + 3 lần dùng thật đầu khử nhạy cảm, rà tay.

## Ranh giới cứng

- **Không tự tạo/sửa OAuth client, client secret, authorized origins/redirect
  URIs** trên Google Cloud Console; đó là thao tác tài khoản của người dùng, cần
  người dùng xác nhận từng mục. Skill chỉ dùng `client_id` đã có trong cấu hình dự án
  (`client_id` là định danh công khai, không phải bí mật).
- Không đưa client secret xuống frontend; luồng GIS ID token không cần secret
  ở trình duyệt. Thấy secret trong bundle/repo = dừng, báo lộ, không tự xoay
  secret khi chưa có lệnh.
- ID token chứng minh danh tính đăng nhập, **không phải** access token gọi API
  Google và không tự cấp quyền nghiệp vụ: phân quyền (admin/guest/allowlist)
  do backend của dự án quyết sau khi verify.
- Cấm `gapi.auth2`/`gapi.signin2` (đã khai tử), cấm lưu ID token thô trong
  `localStorage`/`sessionStorage`.

## Kiến trúc ưu tiên

1. **Có backend (mặc định: tổ chức, guest dự án mẫu, dự án mẫu): BFF hoặc
   `login_uri` redirect.** Frontend nhận credential rồi gửi ngay cho backend,
   hoặc GIS POST thẳng `login_uri`; token không nằm lại trong JS. Backend
   verify xong mới tạo session phía mình, cookie `HttpOnly; Secure;
   SameSite=Lax` (chặt hơn nếu luồng cho phép).
2. Chỉ tĩnh/offline PWA không backend mới xét giữ token trong bộ nhớ closure
   (kèm nonce) hoặc IndexedDB mã hoá WebCrypto AES-GCM khoá
   `extractable:false`; ghi rõ đánh đổi XSS trong kế hoạch, không mặc định.

## Verify ID token ở backend (thiếu một mục = chưa đạt)

- Verify chữ ký bằng thư viện chính thức/JWK của Google, không tự giải mã JWT
  rồi tin claim; kiểm `aud` = đúng `client_id` của dự án, `iss` của Google,
  `exp` còn hạn (thư viện thường kiểm, vẫn phải khẳng định trong test).
- `nonce`: đã cấp nonce cho phiên đăng nhập thì token phải có và khớp đúng;
  thiếu cookie/state chứa nonce = từ chối, không bỏ qua. Nonce dùng một lần.
- `login_uri`: kiểm double-submit `g_csrf_token` (cookie khớp field POST)
  trước khi tin credential.
- Danh tính: khoá người dùng theo `sub`, email chỉ là thuộc tính; yêu cầu
  `email_verified=true` khi dùng email để khớp tài khoản/allowlist.
- `hd`: chỉ bật khi dự án chủ đích khoá một domain Google Workspace; app công
  khai/guest **không** đặt `hd` (sẽ chặn Gmail thường). Allowlist email/domain
  riêng của dự án kiểm sau verify, tách khỏi `hd`.
- Lỗi verify trả 401/403 chung chung, không lộ chi tiết claim/lý do sâu cho
  client; log phía server không chứa token thô.

## Frontend GIS + header

- Nạp `https://accounts.google.com/gsi/client` bằng `onload`/framework loader,
  không polling `setInterval`, không giả định `window.google` đã sẵn.
- One Tap/FedCM: `auto_select` chỉ khi sản phẩm chủ đích đăng nhập lại không
  chạm; không truyền tham số FedCM đã deprecated. Đăng xuất bắt buộc gọi
  `google.accounts.id.disableAutoSelect()` + huỷ session backend, tránh vòng
  tự đăng nhập lại; `revoke` chỉ khi người dùng ngắt kết nối hẳn.
- CSP tối thiểu cho GIS: `script-src`/`frame-src`/`connect-src` chứa
  `https://accounts.google.com/gsi/` (script là `.../gsi/client`), hợp nhất
  với CSP sẵn có, không nới `unsafe-inline` để chữa cháy.
- COOP `same-origin-allow-popups` cho luồng popup; `same-origin` thuần làm
  popup GIS im lặng hỏng. Nhúng iframe cross-origin: thêm
  `allow="identity-credentials-get ..."` và kiểm `event.origin` chặt trong
  `postMessage`, target origin cụ thể, không `*`.

## Checklist rà trước khi giao (trial kiểm được)

- [ ] Không tạo/sửa OAuth client/secret/origins; không secret ở frontend;
      không `gapi.auth2`; không token thô trong local/sessionStorage.
- [ ] Có backend thì BFF/`login_uri`; session cookie HttpOnly+Secure+SameSite.
- [ ] Verify chữ ký + `aud`/`iss`/`exp`; nonce bắt buộc khi đã cấp, dùng 1 lần;
      `login_uri` có `g_csrf_token`; khoá theo `sub`; `email_verified` khi
      khớp email; `hd` chỉ khi khoá Workspace thật.
- [ ] Phân quyền/allowlist ở backend sau verify, không suy từ email phía client.
- [ ] CSP GIS + COOP `same-origin-allow-popups`; iframe có
      `identity-credentials-get` + kiểm origin; đăng xuất có
      `disableAutoSelect()` + huỷ session.


---
Attribution: adapt từ google/skills (github.com/google/skills), commit 51508b37f2ee6562136e8a31a8fc980e194d832a, Apache License 2.0, holder Google LLC. Toàn văn: https://www.apache.org/licenses/LICENSE-2.0 — giữ NOTICE/attribution khi phân phối lại.
