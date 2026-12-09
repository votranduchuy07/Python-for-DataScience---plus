"""Lop va ham ve bieu do: bieu do ket qua phan tich va bieu do khuyet tat du lieu."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from .cau_hinh import CauHinh
from .lam_sach import DoLuongLoi
from .phan_tich import PhanTichTocDo


class BieuDo(ABC):
    """Mot bieu do luu ra mot tep PNG; lop con chi can cai dat cach ve len hinh."""

    kich_thuoc: tuple[float, float] = (9.0, 5.0)

    def __init__(self, ten_tep: str, cau_hinh: CauHinh) -> None:
        """Tao bieu do.

        Tham so:
            ten_tep: ten tep PNG, khong kem thu muc.
            cau_hinh: cau hinh chua muc 'bieu_do'.

        Tra ve:
            None.
        """
        self._ten_tep = ten_tep
        self._kieu = cau_hinh["bieu_do"]

    @property
    def ten_tep(self) -> str:
        """Ten tep PNG cua bieu do."""
        return self._ten_tep

    @abstractmethod
    def ve(self, hinh: Figure) -> None:
        """Ve noi dung bieu do len hinh.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """

    def _trang_tri(self, truc: Axes) -> None:
        mau_chu = self._kieu["mau_chu"]
        for canh in ("top", "right"):
            truc.spines[canh].set_visible(False)
        for canh in ("left", "bottom"):
            truc.spines[canh].set_color(self._kieu["mau_phu"])
        truc.tick_params(colors=mau_chu, labelsize=9)
        truc.xaxis.label.set_color(mau_chu)
        truc.yaxis.label.set_color(mau_chu)
        truc.title.set_color("#0b0b0b")
        truc.grid(axis="both", color="#e4e3df", linewidth=0.6)
        truc.set_axisbelow(True)
        for chu in truc.texts:
            chu.set_fontfamily("sans-serif")

    def luu(self, thu_muc: Path) -> Path:
        """Ve va luu bieu do thanh tep PNG.

        Tham so:
            thu_muc: thu muc dich (phai ton tai).

        Tra ve:
            Duong dan tep PNG vua ghi.
        """
        hinh = Figure(figsize=self.kich_thuoc, layout="constrained")
        self.ve(hinh)
        for truc in hinh.axes:
            self._trang_tri(truc)
        duong_dan = Path(thu_muc) / self.ten_tep
        hinh.savefig(duong_dan, dpi=self._kieu["dpi"], facecolor="white")
        return duong_dan

    def __repr__(self) -> str:
        return f"{type(self).__name__}('{self.ten_tep}')"


# ----------------------------------------------------------------- bieu do ket qua


class HinhTocDoTheoGio(BieuDo):
    """Duong toc do trung vi theo gio trong ngay, moi cap duong mot duong."""

    def __init__(self, ten_tep: str, cau_hinh: CauHinh, phan_tich: PhanTichTocDo) -> None:
        """Tao bieu do tu doi tuong phan tich.

        Tham so:
            ten_tep: ten tep PNG.
            cau_hinh: cau hinh du an.
            phan_tich: doi tuong PhanTichTocDo da nap du lieu sach.

        Tra ve:
            None.
        """
        super().__init__(ten_tep, cau_hinh)
        self._phan_tich = phan_tich
        self._tham_so = cau_hinh["phan_tich"]

    def _theo_gio_du_lon(self, nhom: pd.DataFrame) -> pd.DataFrame:
        """Bo gio co it ban ghi (de trong) va dien du 24 gio de duong bi ngat o cho trong."""
        nhom = nhom[nhom["so_ban_ghi"] >= self._tham_so["so_ban_ghi_toi_thieu_nhom"]]
        return nhom.set_index("gio").reindex(range(24)).reset_index()

    def ve(self, hinh: Figure) -> None:
        """Ve duong toc do trung vi theo gio cho tung cap duong.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        truc = hinh.subplots()
        cot_cap = self._tham_so["cot_cap_duong"]
        for bat_dau, ket_thuc in self._tham_so["gio_cao_diem"]:
            truc.axvspan(bat_dau - 0.5, ket_thuc - 0.5, color="#f1efe8", zorder=0)
        if cot_cap in self._phan_tich.du_lieu.columns:
            bang = self._phan_tich.tong_hop([cot_cap, "gio"])
            for i, (cap, nhom) in enumerate(bang.groupby(cot_cap)):
                nhom = self._theo_gio_du_lon(nhom)
                truc.plot(nhom["gio"], nhom["toc_do_trung_vi"], marker="o", markersize=4,
                          linewidth=2, color=self._kieu["mau"][i % len(self._kieu["mau"])],
                          label=f"Cấp đường {cap}")
        else:
            bang = self._theo_gio_du_lon(self._phan_tich.tong_hop(["gio"]))
            truc.plot(bang["gio"], bang["toc_do_trung_vi"], marker="o", linewidth=2,
                      color=self._kieu["mau"][0], label="Toàn mạng")
        truc.set_xticks(range(0, 24, 2))
        truc.set_xlim(-0.5, 23.5)
        truc.set_ylim(bottom=0)
        truc.set_xlabel("Giờ trong ngày (giờ địa phương)")
        truc.set_ylabel("Tốc độ trung vị (km/h)")
        truc.set_title("Tốc độ trung vị theo giờ và cấp đường (nền xám = giờ cao điểm; "
                       f"bỏ ô < {self._tham_so['so_ban_ghi_toi_thieu_nhom']} bản ghi)")
        hinh.legend(frameon=False, fontsize=9, ncols=4, loc="outside lower center")


class HinhTyLeUnTacTheoGio(BieuDo):
    """Cot ty le ban ghi un tac theo gio, to mau khac cho gio cao diem."""

    def __init__(self, ten_tep: str, cau_hinh: CauHinh, phan_tich: PhanTichTocDo) -> None:
        """Tao bieu do tu doi tuong phan tich.

        Tham so:
            ten_tep: ten tep PNG.
            cau_hinh: cau hinh du an.
            phan_tich: doi tuong PhanTichTocDo da nap du lieu sach.

        Tra ve:
            None.
        """
        super().__init__(ten_tep, cau_hinh)
        self._phan_tich = phan_tich
        self._toi_thieu = cau_hinh["phan_tich"]["so_ban_ghi_toi_thieu"]

    def ve(self, hinh: Figure) -> None:
        """Ve cot ty le un tac theo gio.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        truc = hinh.subplots()
        bang = self._phan_tich.tong_hop(["gio", "la_cao_diem"])
        bang = bang[bang["so_ban_ghi"] >= self._toi_thieu]
        for la_cao_diem, nhan, mau in ((False, "Ngoài giờ cao điểm", self._kieu["mau"][0]),
                                       (True, "Giờ cao điểm", self._kieu["mau"][1])):
            phan = bang[bang["la_cao_diem"] == la_cao_diem]
            truc.bar(phan["gio"], phan["ty_le_un_tac_pt"], width=0.8, color=mau, label=nhan)
        truc.set_xticks(range(0, 24, 2))
        truc.set_xlim(-0.5, 23.5)
        truc.set_ylim(0, 100)
        truc.set_xlabel("Giờ trong ngày (giờ địa phương)")
        truc.set_ylabel("Tỷ lệ bản ghi ùn tắc (%)")
        truc.set_title(f"Tỷ lệ bản ghi có tốc độ < {self._phan_tich.nguong_un_tac:g} km/h theo giờ"
                       f" (chỉ giờ có ≥ {self._toi_thieu} bản ghi)")
        truc.legend(frameon=False, fontsize=9)


class HinhTocDoTheoCapDuong(BieuDo):
    """Hop phan bo toc do cho tung cap duong, tach trong va ngoai gio cao diem."""

    def __init__(self, ten_tep: str, cau_hinh: CauHinh, phan_tich: PhanTichTocDo) -> None:
        """Tao bieu do tu doi tuong phan tich.

        Tham so:
            ten_tep: ten tep PNG.
            cau_hinh: cau hinh du an.
            phan_tich: doi tuong PhanTichTocDo da nap du lieu sach.

        Tra ve:
            None.
        """
        super().__init__(ten_tep, cau_hinh)
        self._phan_tich = phan_tich
        self._tham_so = cau_hinh["phan_tich"]

    def ve(self, hinh: Figure) -> None:
        """Ve bieu do hop toc do theo cap duong.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        truc = hinh.subplots()
        df = self._phan_tich.du_lieu
        cot_cap = self._tham_so["cot_cap_duong"]
        cot_toc_do = self._tham_so["cot_toc_do"]
        cac_cap = sorted(df[cot_cap].dropna().unique()) if cot_cap in df.columns else ["Tất cả"]
        for lech, la_cao_diem, nhan, mau in ((-0.2, False, "Ngoài giờ cao điểm",
                                             self._kieu["mau"][0]),
                                            (0.2, True, "Giờ cao điểm", self._kieu["mau"][1])):
            du_lieu = []
            for cap in cac_cap:
                chon = df["la_cao_diem"] == la_cao_diem
                if cot_cap in df.columns:
                    chon &= df[cot_cap] == cap
                du_lieu.append(df.loc[chon, cot_toc_do].astype(float).to_numpy())
            vi_tri = np.arange(len(cac_cap)) + lech
            co_du_lieu = [len(d) > 0 for d in du_lieu]
            hop = truc.boxplot([d for d, co in zip(du_lieu, co_du_lieu) if co],
                               positions=vi_tri[co_du_lieu], widths=0.35, showfliers=False,
                               patch_artist=True, medianprops={"color": "#0b0b0b"})
            for khoi in hop["boxes"]:
                khoi.set(facecolor=mau, edgecolor=mau, alpha=0.85)
            truc.plot([], [], color=mau, linewidth=8, label=nhan)
        truc.set_xticks(range(len(cac_cap)), [f"Cấp {c}" for c in cac_cap])
        truc.set_ylim(bottom=0)
        truc.set_xlabel("Cấp đường (1 = trục chính, 4 = đường nhỏ)")
        truc.set_ylabel("Tốc độ (km/h)")
        truc.set_title("Phân bố tốc độ theo cấp đường (hộp = P25–P75, vạch = trung vị)")
        truc.legend(frameon=False, fontsize=9)


# ------------------------------------------------------------- bieu do khuyet tat


class HinhLoi(BieuDo):
    """Bieu do khuyet tat du lieu: chua bo do luong loi, bang sach va thong ke lam sach."""

    def __init__(self, ten_tep: str, cau_hinh: CauHinh, do_luong: DoLuongLoi,
                 sau: pd.DataFrame, thong_ke: dict[str, int]) -> None:
        """Tao bieu do khuyet tat.

        Tham so:
            ten_tep: ten tep PNG.
            cau_hinh: cau hinh du an.
            do_luong: doi tuong DoLuongLoi da tinh tren bang tho.
            sau: bang da lam sach.
            thong_ke: ket qua thong_ke_lam_sach.

        Tra ve:
            None.
        """
        super().__init__(ten_tep, cau_hinh)
        self._cau_hinh = cau_hinh
        self._do_luong = do_luong
        self._sau = sau
        self._thong_ke = thong_ke

    def _ghi_so(self, truc: Axes, cac_cot, ngang: bool = False) -> None:
        for khoi in cac_cot:
            gia_tri = khoi.get_width() if ngang else khoi.get_height()
            if ngang:
                truc.annotate(f"{gia_tri:,.0f}".replace(",", "."),
                              (gia_tri, khoi.get_y() + khoi.get_height() / 2),
                              xytext=(3, 0), textcoords="offset points", va="center",
                              fontsize=8, color=self._kieu["mau_chu"])
            else:
                truc.annotate(f"{gia_tri:,.0f}".replace(",", "."),
                              (khoi.get_x() + khoi.get_width() / 2, gia_tri),
                              xytext=(0, 3), textcoords="offset points", ha="center",
                              fontsize=9, color=self._kieu["mau_chu"])


class HinhLoiTongQuan(HinhLoi):
    """Cot so o/dong da xu ly cua bon loai khuyet tat."""

    def ve(self, hinh: Figure) -> None:
        """Ve cot so luong cua bon loai khuyet tat.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        truc = hinh.subplots()
        nhan = {"gia_tri_thieu": "Giá trị thiếu\n(ô)", "ban_ghi_trung": "Bản ghi trùng\n(dòng)",
                "kieu_sai": "Sai kiểu / ngoài miền\n(ô)",
                "danh_muc_chuan_hoa": "Danh mục chuẩn hoá\n(ô)"}
        cot = truc.bar([nhan[k] for k in self._thong_ke], list(self._thong_ke.values()),
                       width=0.6, color=self._kieu["mau"][0], label="Số lượng đã xử lý")
        self._ghi_so(truc, cot)
        truc.set_ylim(0, max(self._thong_ke.values()) * 1.12 + 1)
        truc.set_ylabel("Số ô hoặc số dòng đã xử lý")
        truc.set_xlabel("Loại khuyết tật")
        truc.set_title(f"Bốn loại khuyết tật trong {self._do_luong.so_dong:,} dòng dữ liệu thô"
                       .replace(",", "."))
        truc.legend(frameon=False, fontsize=9)


class HinhGiaTriThieuTheoCot(HinhLoi):
    """Thanh ngang ty le o thieu cua tung cot truoc va sau lam sach."""

    def ve(self, hinh: Figure) -> None:
        """Ve ty le o thieu theo cot.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        truc = hinh.subplots()
        bang = self._do_luong.bang_loi_theo_cot(self._sau)
        bang = bang[bang["so_o_thieu_truoc"] > 0].sort_values("ty_le_thieu_truoc_pt")
        so_dong_sau = max(len(self._sau), 1)
        vi_tri = np.arange(len(bang))
        truoc = truc.barh(vi_tri + 0.2, bang["ty_le_thieu_truoc_pt"], height=0.38,
                          color=self._kieu["mau"][1], label="Trước làm sạch")
        sau = truc.barh(vi_tri - 0.2, bang["so_o_thieu_sau"] / so_dong_sau * 100, height=0.38,
                        color=self._kieu["mau"][0], label="Sau làm sạch")
        for khoi, so_o in zip(sau, bang["so_o_thieu_sau"]):
            truc.annotate(f"{khoi.get_width():.1f}% ({so_o:,} ô)".replace(",", "."),
                          (khoi.get_width(), khoi.get_y() + khoi.get_height() / 2),
                          xytext=(3, 0), textcoords="offset points", va="center",
                          fontsize=8, color=self._kieu["mau_chu"])
        for khoi, so_o in zip(truoc, bang["so_o_thieu_truoc"]):
            truc.annotate(f"{khoi.get_width():.1f}% ({so_o:,} ô)".replace(",", "."),
                          (khoi.get_width(), khoi.get_y() + khoi.get_height() / 2),
                          xytext=(3, 0), textcoords="offset points", va="center",
                          fontsize=8, color=self._kieu["mau_chu"])
        truc.set_yticks(vi_tri, bang["cot"])
        truc.set_xlim(0, 110)
        truc.set_xlabel("Tỷ lệ ô thiếu (% số dòng)")
        truc.set_ylabel("Cột")
        truc.set_title("Giá trị thiếu theo cột: trước và sau làm sạch")
        truc.legend(frameon=False, fontsize=9, loc="lower right")


class HinhSaiKieuTheoCot(HinhLoi):
    """Thanh ngang so o sai kieu hoac ngoai mien gia tri cua tung cot."""

    def ve(self, hinh: Figure) -> None:
        """Ve so o sai kieu theo cot.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        truc = hinh.subplots()
        bang = self._do_luong.bang_loi_theo_cot(self._sau)
        bang = bang[bang["so_o_sai_kieu"] > 0].sort_values("so_o_sai_kieu")
        mien = self._cau_hinh["mien_gia_tri"]
        nhan = [f"{c}  (miền {mien[c][0]}–{mien[c][1] if mien[c][1] is not None else '∞'})"
                if c in mien else c for c in bang["cot"]]
        cot = truc.barh(nhan, bang["so_o_sai_kieu"], height=0.6,
                        color=self._kieu["mau"][1], label="Ô sai kiểu / ngoài miền → để trống")
        self._ghi_so(truc, cot, ngang=True)
        truc.set_xlim(0, max(bang["so_o_sai_kieu"].max() if len(bang) else 1, 1) * 1.15)
        truc.set_xlabel("Số ô")
        truc.set_ylabel("Cột (miền giá trị hợp lệ)")
        truc.set_title("Giá trị sai kiểu hoặc nằm ngoài miền hợp lệ theo cột")
        truc.legend(frameon=False, fontsize=9, loc="lower right")


class HinhPhanBoTocDo(HinhLoi):
    """Bieu do tan suat toc do truoc va sau lam sach, danh dau vung ngoai mien."""

    def ve(self, hinh: Figure) -> None:
        """Ve tan suat toc do truoc va sau lam sach.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        truc = hinh.subplots()
        cot = self._cau_hinh["phan_tich"]["cot_toc_do"]
        cao = self._cau_hinh["mien_gia_tri"][cot][1]
        truoc = self._do_luong.toc_do_tho().dropna()
        sau = self._sau[cot].astype(float)
        bien = np.arange(0, max(truoc.max(), cao) + 6, 5)
        truc.axvspan(cao, bien[-1], color="#fbe3da", zorder=0,
                     label=f"Ngoài miền hợp lệ (> {cao} km/h)")
        truc.hist(truoc, bins=bien, histtype="step", linewidth=2, color=self._kieu["mau"][1],
                  label=f"Trước làm sạch ({len(truoc):,} bản ghi)".replace(",", "."))
        truc.hist(sau, bins=bien, histtype="step", linewidth=2, color=self._kieu["mau"][0],
                  label=f"Sau làm sạch ({len(sau):,} bản ghi)".replace(",", "."))
        truc.set_yscale("log")
        truc.set_xlim(0, bien[-1])
        truc.set_xlabel("Tốc độ (km/h), nhóm 5 km/h")
        truc.set_ylabel("Số bản ghi (thang log)")
        truc.set_title("Phân bố tốc độ trước và sau làm sạch")
        truc.legend(frameon=False, fontsize=9)


class HinhChuanHoaDanhMuc(HinhLoi):
    """Hai khung: gia tri loai duong bi gop thanh 'khac' va so gia tri khac nhau truoc/sau."""

    kich_thuoc = (12.0, 5.5)

    def ve(self, hinh: Figure) -> None:
        """Ve cac gia tri danh muc bi chuan hoa.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        trai, *cac_phai = hinh.subplots(1, 3, width_ratios=[1.6, 0.7, 0.7])
        tham_so = self._cau_hinh["chuan_hoa_danh_muc"]
        dem = self._do_luong.dem_loai_tho()
        bi_gop = dem[~dem.index.isin(tham_so["loai_hop_le"])].head(15).sort_values()
        cot = trai.barh(bi_gop.index.astype(str), bi_gop.to_numpy(), height=0.6,
                        color=self._kieu["mau"][1],
                        label=f"Gộp thành '{tham_so['gia_tri_khac']}'")
        self._ghi_so(trai, cot, ngang=True)
        trai.set_xlim(0, max(bi_gop.max() if len(bi_gop) else 1, 1) * 1.2)
        trai.set_xlabel("Số bản ghi")
        trai.set_ylabel(f"Giá trị gốc của cột {tham_so['cot_loai']}")
        trai.set_title("Giá trị không phải loại đường (15 giá trị nhiều nhất)")
        trai.legend(frameon=False, fontsize=9, loc="lower right")

        bang = self._do_luong.so_gia_tri_danh_muc(self._sau)
        for truc, (_, dong) in zip(cac_phai, bang.iterrows()):
            cot = truc.bar(["Trước", "Sau"], [dong["so_gia_tri_truoc"], dong["so_gia_tri_sau"]],
                           width=0.6, color=[self._kieu["mau"][1], self._kieu["mau"][0]])
            self._ghi_so(truc, cot)
            truc.set_ylim(0, dong["so_gia_tri_truoc"] * 1.15)
            truc.set_xlabel("Chuẩn hoá")
            truc.set_ylabel("Số giá trị khác nhau")
            truc.set_title(f"Cột {dong['cot']}")


class HinhBanGhiTrungTheoThang(HinhLoi):
    """Cot ty le ban ghi trung theo thang."""

    def ve(self, hinh: Figure) -> None:
        """Ve ty le ban ghi trung theo thang.

        Tham so:
            hinh: doi tuong Figure rong.

        Tra ve:
            None.
        """
        truc = hinh.subplots()
        bang = self._do_luong.trung_theo_thang()
        cot = truc.bar(bang["thang"], bang["ty_le_trung_pt"], width=0.6,
                       color=self._kieu["mau"][1], label="Tỷ lệ bản ghi gửi lặp")
        for khoi, so_trung, tong in zip(cot, bang["so_ban_ghi_trung"], bang["so_ban_ghi"]):
            truc.annotate(f"{so_trung:,}/{tong:,}".replace(",", "."),
                          (khoi.get_x() + khoi.get_width() / 2, khoi.get_height()),
                          xytext=(0, 3), textcoords="offset points", ha="center",
                          fontsize=7, color=self._kieu["mau_chu"])
        tham_so = self._cau_hinh["ban_ghi_trung"]
        truc.set_ylim(0, max(bang["ty_le_trung_pt"].max(), 1) * 1.2)
        truc.tick_params(axis="x", rotation=45)
        truc.set_xlabel("Tháng")
        truc.set_ylabel("Bản ghi trùng (% số bản ghi của tháng)")
        truc.set_title(f"Bản ghi trùng theo tháng (cùng {', '.join(tham_so['khoa'])} "
                       f"trong cùng cửa sổ {tham_so['cua_so']}); nhãn = trùng/tổng")
        truc.legend(frameon=False, fontsize=9)


class BoVeBieuDo:
    """Giu danh sach bieu do va luu tat ca vao mot thu muc."""

    def __init__(self, cac_bieu_do: list[BieuDo]) -> None:
        """Tao bo ve.

        Tham so:
            cac_bieu_do: danh sach bieu do theo thu tu luu.

        Tra ve:
            None.
        """
        self._cac_bieu_do = list(cac_bieu_do)

    @classmethod
    def cho_ket_qua(cls, df: pd.DataFrame, cau_hinh: CauHinh) -> BoVeBieuDo:
        """Tao bo ba bieu do ket qua tu bang da lam sach.

        Tham so:
            df: bang da lam sach.
            cau_hinh: cau hinh du an.

        Tra ve:
            Doi tuong BoVeBieuDo.

        Ngoai le:
            DuLieuRongError, ThieuCotError: nhu PhanTichTocDo.
        """
        phan_tich = PhanTichTocDo(df, cau_hinh)
        return cls([
            HinhTocDoTheoGio("h1_toc_do_theo_gio.png", cau_hinh, phan_tich),
            HinhTyLeUnTacTheoGio("h2_ty_le_un_tac_theo_gio.png", cau_hinh, phan_tich),
            HinhTocDoTheoCapDuong("h3_toc_do_theo_cap_duong.png", cau_hinh, phan_tich),
        ])

    @classmethod
    def cho_khuyet_tat(cls, truoc: pd.DataFrame, sau: pd.DataFrame,
                       thong_ke: dict[str, int], cau_hinh: CauHinh) -> BoVeBieuDo:
        """Tao bo sau bieu do mo ta khuyet tat du lieu truoc va sau lam sach.

        Tham so:
            truoc: bang du lieu tho.
            sau: bang da lam sach.
            thong_ke: ket qua thong_ke_lam_sach(truoc, sau).
            cau_hinh: cau hinh du an.

        Tra ve:
            Doi tuong BoVeBieuDo.
        """
        do_luong = DoLuongLoi(truoc, cau_hinh)
        cac_lop = [
            ("h4_loi_tong_quan.png", HinhLoiTongQuan),
            ("h5_loi_gia_tri_thieu_theo_cot.png", HinhGiaTriThieuTheoCot),
            ("h6_loi_sai_kieu_theo_cot.png", HinhSaiKieuTheoCot),
            ("h7_loi_phan_bo_toc_do.png", HinhPhanBoTocDo),
            ("h8_loi_chuan_hoa_danh_muc.png", HinhChuanHoaDanhMuc),
            ("h9_loi_ban_ghi_trung_theo_thang.png", HinhBanGhiTrungTheoThang),
        ]
        return cls([lop(ten, cau_hinh, do_luong, sau, thong_ke) for ten, lop in cac_lop])

    def __len__(self) -> int:
        return len(self._cac_bieu_do)

    def __iter__(self) -> Iterator[BieuDo]:
        return iter(self._cac_bieu_do)

    def luu_tat_ca(self, thu_muc: str | Path) -> list[Path]:
        """Luu moi bieu do vao thu muc, tao thu muc neu chua co.

        Tham so:
            thu_muc: thu muc dich.

        Tra ve:
            Danh sach duong dan tep PNG theo thu tu.
        """
        thu_muc = Path(thu_muc)
        thu_muc.mkdir(parents=True, exist_ok=True)
        return [bieu_do.luu(thu_muc) for bieu_do in self]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve ba bieu do ket qua tu bang da lam sach va luu vao thu_muc_ra.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: thu muc ghi tep PNG; tao moi neu chua co.

    Tra ve:
        Danh sach duong dan cac tep PNG da ghi.

    Ngoai le:
        DuLieuRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot toc do hoac cot thoi gian.
    """
    return BoVeBieuDo.cho_ket_qua(df, CauHinh.mac_dinh()).luu_tat_ca(thu_muc_ra)
