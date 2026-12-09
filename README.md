# Toc do giao thong TP.HCM trong va ngoai gio cao diem

## Cau hoi phan tich

Toc do di chuyen tren cac doan duong TP.HCM giam bao nhieu phan tram trong gio cao diem so voi
ngoai gio cao diem, khung gio nao co ty le un tac cao nhat, va cap duong nao cham nhat?

## Nguon du lieu

| Tep | Noi dung | So dong | So cot | Moc thoi gian |
|---|---|---|---|---|
| `data/raw/segments.csv` | Thong tin doan duong (nut dau/cuoi, chieu dai, cap duong, ten, loai duong OSM) | 84.633 | 11 | 2020-10-18 – 2021-04 |
| `data/raw/segment_status.csv` | Toc do ghi nhan tren tung doan duong | 90.938 | 4 | 2020-07-03 – 2021-04-22 |

Hai tep ghep theo khoa `segment_status.segment_id` = `segments._id` (ghep trai, khoa mo coi duoc
dem va ghi nhat ky). Tep `segments.csv` lon hon 5 MB. Bang sau hop nhat co 90.938 dong.
Nguon tai va giay phep: *(nhom dien duong dan va giay phep cua bo du lieu)*.

## Cach chay

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows;  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
# dat segments.csv va segment_status.csv vao data/raw/
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
pytest -q
```

Chay tung giai doan: `python chay.py --giai-doan nap | lam-sach | phan-tich | bieu-do`.
Ket qua nam trong `ket_qua/` (hinh, bang, `tom_tat.json`, `nhat_ky.log`).

## Cau truc thu muc

```
nhomXX_toc_do_giao_thong/
|-- README.md, PHAN_CONG.md, requirements.txt, cau_hinh.yaml, chay.py, pyproject.toml, .gitignore
|-- data/raw/        du lieu goc, chi doc
|-- data/external/   bang tra cuu ngoai (hien chua dung)
|-- data/interim/    bang hop nhat va cac tep json trung gian
|-- data/processed/  bang da lam sach
|-- src/giao_thong/  __init__, cau_hinh, lop_co_so, nap, lam_sach, phan_tich, bieu_do, quy_trinh
|-- tests/           du_lieu_mau/ (kem DAP_AN.md) va 4 tep test_*.py
|-- notebooks/       1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/         hinh/, bang/, tom_tat.json, nhat_ky.log
`-- tai_lieu/        tu_dien_du_lieu.md, BAO_CAO.pdf, SLIDE.pdf
```

## Danh sach lop

| Lop | Tep | Trach nhiem |
|---|---|---|
| `LoiDoAn` (+ `CauHinhError`, `TepKhongTonTaiError`, `DinhDangKhongHoTroError`, `ThieuCotError`, `DuLieuRongError`, `CotToanGiaTriThieuError`, `KhongKhopError`) | `lop_co_so.py` | Cac ngoai le rieng cua chuong trinh, ke thua `Exception`. |
| `NguonDuLieu` (truu tuong) | `lop_co_so.py` | Giao dien chung cho mot tep du lieu: phuong thuc truu tuong `doc()` va thuoc tinh `loai`. |
| `CauHinh` | `cau_hinh.py` | Doc `cau_hinh.yaml`, kiem tra khoa bat buoc, giai duong dan tuong doi. |
| `NapCsv` | `nap.py` | Doc tep CSV, giu moi o dang chuoi. |
| `NapJson` | `nap.py` | Doc tep JSON (co the long nhau) va lam phang. |
| `HopNhatNguon` | `nap.py` | Ghep bang trang thai voi bang doan duong theo khoa, dem khoa khong khop. |
| `BoNapDuLieu` | `nap.py` | Chon lop nap theo duoi tep, nhan dien vai tro tep theo tap cot, goi hop nhat. |
| `BuocLamSach` (truu tuong) | `lam_sach.py` | Giao dien mot buoc lam sach: `ap_dung(df)` tra ve bang moi va so luong da xu ly. |
| `ChuyenKieuDuLieu` | `lam_sach.py` | Chuyen cot so/thoi gian ve dung kieu; tach so bang regex; o ngoai mien thanh thieu. |
| `ChuanHoaDanhMuc` | `lam_sach.py` | Gop bien the ten duong (hoa/thuong, khoang trang, Unicode) va gop loai khong phai duong. |
| `XuLyGiaTriThieu` | `lam_sach.py` | Xu ly o thieu theo quy tac tung cot: bo dong, dien hang so, dien trung vi nhom. |
| `LoaiBanGhiTrung` | `lam_sach.py` | Bo ban ghi gui lap cung khoa trong cung cua so thoi gian. |
| `BaoCaoLamSach` | `lam_sach.py` | Ghi so o/dong da xu ly cua bon loai khuyet tat. |
| `BoLamSach` | `lam_sach.py` | Chay tuan tu cac `BuocLamSach` tren ban sao du lieu va lap bao cao. |
| `DoLuongLoi` | `lam_sach.py` | Do khuyet tat tren bang tho theo cot va theo thang de bao cao va ve hinh. |
| `PhanTichTocDo` | `phan_tich.py` | Them cot gio/cao diem/un tac, tong hop theo nhom, tra loi cau hoi. |
| `BieuDo` (truu tuong) | `bieu_do.py` | Mot bieu do luu ra PNG; lop con cai dat `ve(hinh)`. |
| `HinhTocDoTheoGio`, `HinhTyLeUnTacTheoGio`, `HinhTocDoTheoCapDuong` | `bieu_do.py` | Ba bieu do ket qua tra loi cau hoi. |
| `HinhLoi` va 6 lop con (`HinhLoiTongQuan`, `HinhGiaTriThieuTheoCot`, `HinhSaiKieuTheoCot`, `HinhPhanBoTocDo`, `HinhChuanHoaDanhMuc`, `HinhBanGhiTrungTheoThang`) | `bieu_do.py` | Bieu do khuyet tat du lieu truoc va sau lam sach. |
| `BoVeBieuDo` | `bieu_do.py` | Giu danh sach bieu do va luu tat ca vao mot thu muc. |
| `QuyTrinh` | `quy_trinh.py` | Dieu phoi bon giai doan, ghi tep trung gian va `tom_tat.json`. |

Ke thua: `NguonDuLieu` → `NapCsv`, `NapJson`; `BuocLamSach` → 4 buoc; `BieuDo` → 3 hinh ket qua
va `HinhLoi` → 6 hinh khuyet tat. Quan he chua: `BoNapDuLieu` chua `HopNhatNguon`; `BoLamSach`
chua danh sach `BuocLamSach`; `BoVeBieuDo` chua danh sach `BieuDo`; cac hinh ket qua chua
`PhanTichTocDo`; cac hinh khuyet tat chua `DoLuongLoi`.

## Quyet dinh lam sach du lieu

| Khuyet tat | Cach xu ly | Ly do |
|---|---|---|
| `max_velocity` thieu 90,5% so dong (82.320 o) | Dien trung vi theo `street_level` | Toc do cho phep phu thuoc cap duong; bo dong se mat gan het du lieu, dien trung vi chung se xoa khac biet giua cap duong. |
| `street_name` trong (1 o sau hop nhat) | Dien "Khong ro" | Ten duong khong dung de tinh toan; bo dong lam mat ban ghi toc do hop le. |
| Khoa mo coi / thieu `segment_id`, `updated_at`, `velocity`, `street_level` | Bo dong (107 dong) | Khong co cac cot nay thi ban ghi khong tra loi duoc cau hoi; dien gia tri se tao toc do gia. |
| `velocity` > 120 km/h (107 o) | Danh dau sai (de trong) roi bo dong | Toc do vuot 120 km/h trong noi do la loi do; giu lai keo lech trung binh va ty le un tac. |
| `length` = 0 (162 o) | Danh dau sai roi dien trung vi theo `street_type` | Doan duong khong the dai 0 m; chi la thong tin phu nen dien, khong bo ban ghi toc do. |
| Chuoi so co don vi (vd "20 km/h") | Tach so bang bieu thuc chinh quy, dem vao `kieu_sai` | Giu duoc gia tri thay vi bo; dem rieng de biet muc do. |
| Ten duong viet khac nhau ("Quoc Lo 1" / "Quoc lo 1", " Bau Cat ") | Chuan hoa NFC, bo khoang trang thua, gop theo dang xuat hien nhieu nhat (1.150 o) | Neu khong gop, cung mot duong bi tach thanh nhieu nhom khi tong hop. |
| `street_type` la loai khong phai duong (house, school, fuel, …) | Gop thanh "khac" (151 o) | Day la nhan OSM gan nham; giu nguyen se tao 13 nhom gan nhu rong. |
| Ban ghi gui lap: cung `segment_id`, `velocity` trong cung 1 phut | Giu ban ghi dau, bo 16.376 dong | Thiet bi gui lap lam mot trang thai duoc dem nhieu lan, keo ty le un tac len (90% ban ghi trung co toc do 1 km/h). Cua so 1 phut chinh duoc trong `cau_hinh.yaml`. |

Tong hop `thong_ke_lam_sach`: gia_tri_thieu 82.590, ban_ghi_trung 16.376, kieu_sai 269,
danh_muc_chuan_hoa 1.301. O sai kieu bi doi thanh gia tri thieu roi duoc buoc xu ly thieu xu ly,
nen 269 o nay cung nam trong 82.590.

## Ket qua chinh

So lieu lay tu `ket_qua/tom_tat.json` (90.938 dong tho → 74.455 dong sach):

| Chi so | Gia tri |
|---|---|
| Toc do trung vi trong gio cao diem (7–9h, 16–19h) | 20,0 km/h |
| Toc do trung vi ngoai gio cao diem | 31,0 km/h |
| Muc giam toc do trong gio cao diem | 35,48% |
| Khung gio co ty le un tac (< 10 km/h) cao nhat | 9h, 52,33% ban ghi |
| Ty le un tac chung | 27,43% |
| Cap duong cham nhat | Cap 4, trung vi 21,0 km/h |

## Moi truong

Python 3.14.8, Windows 11 (10.0.26300). Thu vien ghim trong `requirements.txt`.
