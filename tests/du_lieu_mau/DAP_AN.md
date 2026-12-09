# Dap an tinh tay cho bo du lieu mau

Bang hop nhat: 9 dong (segment_status ghep trai voi segments theo segment_id = _id).

| Khuyet tat | So luong | Chi tiet |
|---|---|---|
| kieu_sai | 3 | velocity 250 (> 120, dong 3); velocity "20 km/h" (phai tach so, dong 4); length 0 (doan 1, dong 2) |
| danh_muc_chuan_hoa | 4 | "Quoc lo 1" -> "Quoc Lo 1" (dong 2); " Bau Cat " -> "Bau Cat" (dong 3, 6); house -> khac (dong 5) |
| gia_tri_thieu | 13 | updated_at 1 (dong 6); velocity 1 (dong 3, sau khi bo gia tri 250); street_level 1, street_type 1 (dong 7 khoa mo coi); street_name 2 (dong 5, 7); max_velocity 5 (dong 2, 3, 5, 6, 7); length 2 (dong 2, 7) |
| ban_ghi_trung | 1 | dong 1 trung dong 0 (cung doan 0, toc do 30, cung phut 00:10 UTC) |

Bo 3 dong thieu cot bat buoc (dong 3, 6, 7) va 1 dong trung -> con 5 dong.

Phan tich (gio dia phuong UTC+7, cao diem [7,9) va [16,19), nguong un tac 10 km/h):
dong 0 (07h, cap 1, 30), dong 2 (10h, cap 1, 45), dong 4 (11h, cap 2, 20),
dong 5 (16h, cap 4, 5), dong 8 (18h, cap 2, 25).
Trung vi cao diem 25; ngoai cao diem 32.5; muc giam 23.08%; gio un tac nhat 16 (100%);
cap duong cham nhat 4 (5 km/h).
