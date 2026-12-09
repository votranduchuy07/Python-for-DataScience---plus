# Tu dien du lieu

## Nguon 1 — `data/raw/segments.csv` (doan duong, 84.633 dong, 11 cot)

| Cot | Kieu sau lam sach | Don vi | Mien gia tri | Y nghia |
|---|---|---|---|---|
| `_id` | Int64 | — | 0 – 84.632, duy nhat | Ma doan duong; khoa ghep voi `segment_id` |
| `created_at` | (bo khi hop nhat) | ISO 8601 UTC | 2020-10-18 | Thoi diem tao ban ghi doan duong |
| `updated_at` | (bo khi hop nhat) | ISO 8601 UTC | 2020-10-18 – 2021-04 | Thoi diem cap nhat ban ghi doan duong |
| `s_node_id` | Int64 | — | ma nut OpenStreetMap | Nut dau doan |
| `e_node_id` | Int64 | — | ma nut OpenStreetMap | Nut cuoi doan |
| `length` | float | met | ≥ 1 (gia tri 0 coi la sai) | Chieu dai doan duong |
| `street_id` | Int64 | — | ma duong OpenStreetMap | Duong chua doan |
| `max_velocity` | float | km/h | 5 – 120 | Toc do toi da cho phep; 88% o trong o ban tho |
| `street_level` | Int64 | cap | 1 – 4 | Cap duong: 1 truc chinh (quoc lo, cao toc) … 4 duong nho |
| `street_name` | chuoi | — | ten duong tieng Viet; "Khong ro" khi thieu | Ten duong |
| `street_type` | chuoi | — | loai duong OSM hop le (xem `cau_hinh.yaml`) hoac "khac" | Loai duong theo OpenStreetMap |

## Nguon 2 — `data/raw/segment_status.csv` (trang thai toc do, 90.938 dong, 4 cot)

| Cot | Kieu sau lam sach | Don vi | Mien gia tri | Y nghia |
|---|---|---|---|---|
| `_id` | Int64 | — | duy nhat | Ma ban ghi trang thai |
| `updated_at` | datetime (Asia/Ho_Chi_Minh) | thoi diem | 2020-07-03 – 2021-04-22 | Thoi diem ghi nhan toc do; tep goc o UTC, doi sang gio dia phuong |
| `segment_id` | Int64 | — | tham chieu `segments._id` | Doan duong duoc ghi nhan |
| `velocity` | float | km/h | 0 – 120 | Toc do ghi nhan tren doan duong |

## Bang da lam sach — `data/processed/du_lieu_sach.pkl` (74.455 dong)

Gom 4 cot cua nguon 2 va 8 cot cua nguon 1 (khong co `created_at`, `updated_at` cua nguon 1).
Cot dan xuat duoc tao trong khau phan tich (`PhanTichTocDo`), khong luu vao tep:

| Cot | Kieu | Don vi | Mien gia tri | Y nghia |
|---|---|---|---|---|
| `gio` | int | gio | 0 – 23 | Gio dia phuong cua `updated_at` |
| `la_cao_diem` | bool | — | True/False | Gio thuoc mot khung `phan_tich.gio_cao_diem` |
| `la_un_tac` | bool | — | True/False | `velocity` < `phan_tich.nguong_un_tac` (10 km/h) |

## Bang ket qua

| Tep | Noi dung |
|---|---|
| `ket_qua/bang/b1_tong_hop_theo_gio.csv` | Thong ke toc do theo gio (so ban ghi, trung binh, trung vi, P25, P75, do lech chuan, ty le un tac %) |
| `ket_qua/bang/b2_tong_hop_theo_cap_duong_cao_diem.csv` | Cung cac cot, nhom theo cap duong x cao diem |
| `ket_qua/bang/b3_khuyet_tat_theo_cot.csv` | So o thieu truoc/sau va so o sai kieu cua tung cot |
| `ket_qua/bang/b4_ban_ghi_trung_theo_thang.csv` | So ban ghi, so ban ghi trung, ty le trung (%) theo thang |
