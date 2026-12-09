"""Lop va ham lam sach: chuyen kieu, chuan hoa danh muc, xu ly gia tri thieu, loai ban ghi trung."""

from __future__ import annotations

import logging
import re
import unicodedata
from abc import ABC, abstractmethod
from collections.abc import Iterator
from typing import ClassVar

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    CotToanGiaTriThieuError,
    DuLieuRongError,
    KhongKhopError,
    kiem_tra_cot,
)

nhat_ky = logging.getLogger(__name__)

MAU_SO = re.compile(r"(-?\d+(?:[.,]\d+)?)")
MAU_KHOANG_TRANG = re.compile(r"\s+")


def _lam_trong_thanh_thieu(cot: pd.Series) -> pd.Series:
    """Bien chuoi rong hoac chi co khoang trang thanh gia tri thieu."""
    chuoi = cot.astype(object)
    la_trong = chuoi.map(lambda v: isinstance(v, str) and v.strip() == "")
    return chuoi.where(~la_trong, None)


class BuocLamSach(ABC):
    """Mot buoc lam sach doc lap: nhan bang, tra ve bang moi va so o/dong da xu ly."""

    khoa_thong_ke: ClassVar[str] = ""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Tao buoc lam sach.

        Tham so:
            cau_hinh: cau hinh chua tham so cua buoc.

        Tra ve:
            None.
        """
        self._cau_hinh = cau_hinh
        self.dong_bi_loai = 0

    @abstractmethod
    def ap_dung(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Ap dung buoc lam sach len mot ban sao cua df.

        Tham so:
            df: bang dau vao (khong bi sua).

        Tra ve:
            Cap (bang moi, so o hoac so dong da xu ly).
        """

    def __repr__(self) -> str:
        return f"{type(self).__name__}(khoa_thong_ke='{self.khoa_thong_ke}')"


class ChuyenKieuDuLieu(BuocLamSach):
    """Chuyen cot so va cot thoi gian ve dung kieu; o sai kieu/ngoai mien thanh gia tri thieu."""

    khoa_thong_ke = "kieu_sai"

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Tao buoc chuyen kieu.

        Tham so:
            cau_hinh: cau hinh chua muc 'kieu_cot', 'mien_gia_tri', 'mui_gio'.

        Tra ve:
            None.
        """
        super().__init__(cau_hinh)
        self.so_sai_theo_cot: dict[str, int] = {}

    @staticmethod
    def tach_so(chuoi: pd.Series) -> pd.Series:
        """Trich so dau tien trong chuoi bang bieu thuc chinh quy, vi du '40 km/h' -> 40.0.

        Tham so:
            chuoi: cot chuoi.

        Tra ve:
            Cot so thuc; o khong co so nao thanh NaN.
        """
        so = chuoi.astype("string").str.extract(MAU_SO, expand=False).str.replace(",", ".")
        return pd.to_numeric(so, errors="coerce").astype(float)

    def _chuyen_cot_so(self, cot: pd.Series, la_so_nguyen: bool,
                       mien: list | None) -> tuple[pd.Series, int]:
        goc = _lam_trong_thanh_thieu(cot)
        co_gia_tri = goc.notna()
        gia_tri = pd.to_numeric(goc, errors="coerce").astype(float)
        can_tach = co_gia_tri & gia_tri.isna()
        gia_tri = gia_tri.where(~can_tach, self.tach_so(goc.where(can_tach)))
        sai = can_tach.copy()
        if mien is not None:
            thap = -np.inf if mien[0] is None else mien[0]
            cao = np.inf if mien[1] is None else mien[1]
            ngoai_mien = gia_tri.notna() & ((gia_tri < thap) | (gia_tri > cao))
            sai |= ngoai_mien
            gia_tri = gia_tri.mask(ngoai_mien)
        if la_so_nguyen:
            khong_nguyen = gia_tri.notna() & (gia_tri != np.floor(gia_tri))
            sai |= khong_nguyen
            return gia_tri.mask(khong_nguyen).round().astype("Int64"), int(sai.sum())
        return gia_tri, int(sai.sum())

    def _chuyen_cot_thoi_gian(self, cot: pd.Series) -> tuple[pd.Series, int]:
        goc = _lam_trong_thanh_thieu(cot)
        thoi_gian = pd.to_datetime(goc, utc=True, format="ISO8601", errors="coerce")
        sai = goc.notna() & thoi_gian.isna()
        if sai.any():
            bu = pd.to_datetime(goc.where(sai), utc=True, format="mixed", errors="coerce")
            thoi_gian = thoi_gian.fillna(bu)
        return thoi_gian.dt.tz_convert(self._cau_hinh["mui_gio"]), int(sai.sum())

    def ap_dung(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuyen kieu cac cot khai bao trong muc 'kieu_cot' cua cau hinh.

        Tham so:
            df: bang dau vao, cot dang chuoi.

        Tra ve:
            Cap (bang moi, so o sai kieu hoac ngoai mien gia tri).
        """
        ket_qua = df.copy()
        kieu = self._cau_hinh["kieu_cot"]
        mien = self._cau_hinh["mien_gia_tri"]
        self.so_sai_theo_cot = {}
        for ten_cot in kieu.get("so_nguyen", []) + kieu.get("so_thuc", []):
            if ten_cot in ket_qua.columns:
                la_nguyen = ten_cot in kieu.get("so_nguyen", [])
                ket_qua[ten_cot], so_sai = self._chuyen_cot_so(
                    ket_qua[ten_cot], la_nguyen, mien.get(ten_cot))
                self.so_sai_theo_cot[ten_cot] = so_sai
                nhat_ky.info("  chuyen kieu cot %s: %d o sai kieu/ngoai mien", ten_cot, so_sai)
        for ten_cot in kieu.get("thoi_gian", []):
            if ten_cot in ket_qua.columns:
                ket_qua[ten_cot], so_sai = self._chuyen_cot_thoi_gian(ket_qua[ten_cot])
                self.so_sai_theo_cot[ten_cot] = so_sai
                nhat_ky.info("  chuyen kieu cot %s: %d o sai dinh dang thoi gian", ten_cot, so_sai)
        return ket_qua, sum(self.so_sai_theo_cot.values())


class ChuanHoaDanhMuc(BuocLamSach):
    """Dua cac bien the viet khac nhau cua cung mot danh muc ve mot dang chuan."""

    khoa_thong_ke = "danh_muc_chuan_hoa"

    @staticmethod
    def chuan_hoa_chuoi(gia_tri: object) -> object:
        """Chuan hoa Unicode NFC, gop khoang trang lien tiep, bo khoang trang hai dau.

        Tham so:
            gia_tri: mot o bat ky.

        Tra ve:
            Chuoi da chuan hoa, hoac None neu o rong hay thieu.
        """
        if not isinstance(gia_tri, str):
            return None
        chuoi = MAU_KHOANG_TRANG.sub(" ", unicodedata.normalize("NFC", gia_tri)).strip()
        return chuoi or None

    def _gop_bien_the_ten(self, cot: pd.Series) -> pd.Series:
        sach = cot.astype(object).map(self.chuan_hoa_chuoi)
        khoa = sach.map(lambda v: v.casefold() if isinstance(v, str) else None)
        dem = pd.DataFrame({"khoa": khoa, "dang": sach}).dropna().value_counts().reset_index()
        dem = dem.sort_values(["khoa", "count", "dang"], ascending=[True, False, True])
        dang_chuan = dem.drop_duplicates("khoa").set_index("khoa")["dang"]
        return khoa.map(dang_chuan).astype(object).where(sach.notna(), None)

    def _gop_loai(self, cot: pd.Series) -> pd.Series:
        tham_so = self._cau_hinh["chuan_hoa_danh_muc"]
        sach = cot.astype(object).map(self.chuan_hoa_chuoi).map(
            lambda v: v.lower() if isinstance(v, str) else None)
        hop_le = sach.isin(tham_so["loai_hop_le"]) | sach.isna()
        return sach.where(hop_le, tham_so["gia_tri_khac"])

    def ap_dung(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Chuan hoa cot ten va cot loai khai bao trong muc 'chuan_hoa_danh_muc'.

        Tham so:
            df: bang dau vao.

        Tra ve:
            Cap (bang moi, so o co gia tri bi doi sang dang chuan).
        """
        ket_qua = df.copy()
        tham_so = self._cau_hinh["chuan_hoa_danh_muc"]
        tong = 0
        cac_cot = [(c, self._gop_bien_the_ten) for c in tham_so["cot_ten"]]
        cac_cot.append((tham_so["cot_loai"], self._gop_loai))
        for ten_cot, ham in cac_cot:
            if ten_cot not in ket_qua.columns:
                continue
            goc = ket_qua[ten_cot].astype(object)
            moi = ham(goc)
            doi = goc.notna() & moi.notna() & (goc != moi)
            ket_qua[ten_cot] = moi
            tong += int(doi.sum())
            nhat_ky.info("  chuan hoa cot %s: %d o, %d -> %d gia tri khac nhau", ten_cot,
                         int(doi.sum()), goc.nunique(), moi.nunique())
        return ket_qua, tong


class XuLyGiaTriThieu(BuocLamSach):
    """Xu ly o thieu theo cach rieng tung cot: bo dong, dien hang so, hoac dien trung vi nhom."""

    khoa_thong_ke = "gia_tri_thieu"

    def ap_dung(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Xu ly gia tri thieu theo muc 'xu_ly_thieu' cua cau hinh.

        Tham so:
            df: bang dau vao da chuyen kieu.

        Tra ve:
            Cap (bang moi, so o thieu da duoc xu ly bang cach dien hoac bo dong).

        Ngoai le:
            CotToanGiaTriThieuError: khi cot can dien trung vi khong co gia tri nao.
        """
        quy_tac = {c: q for c, q in self._cau_hinh["xu_ly_thieu"].items() if c in df.columns}
        tong = int(sum(df[c].isna().sum() for c in quy_tac))

        cot_bo_dong = [c for c, q in quy_tac.items() if q["cach"] == "loai_dong"]
        ket_qua = df.dropna(subset=cot_bo_dong) if cot_bo_dong else df.copy()
        self.dong_bi_loai = len(df) - len(ket_qua)

        for ten_cot, q in quy_tac.items():
            if q["cach"] == "dien_gia_tri":
                ket_qua[ten_cot] = ket_qua[ten_cot].astype(object).fillna(q["gia_tri"])
        for ten_cot, q in quy_tac.items():
            if q["cach"] == "dien_trung_vi_theo":
                ket_qua[ten_cot] = self._dien_trung_vi(ket_qua, ten_cot, q["nhom"])
        nhat_ky.info("  xu ly thieu: %d o thieu, bo %d dong thieu cot %s",
                     tong, self.dong_bi_loai, cot_bo_dong)
        return ket_qua, tong

    @staticmethod
    def _dien_trung_vi(df: pd.DataFrame, ten_cot: str, cot_nhom: str) -> pd.Series:
        cot = df[ten_cot].astype(float)
        if not cot.isna().any():
            return cot
        trung_vi_chung = cot.median()
        if np.isnan(trung_vi_chung):
            raise CotToanGiaTriThieuError(
                f"Cot '{ten_cot}' toan gia tri thieu, khong tinh duoc trung vi de dien")
        if cot_nhom in df.columns:
            cot = cot.fillna(cot.groupby(df[cot_nhom].astype(str)).transform("median"))
        return cot.fillna(trung_vi_chung)


class LoaiBanGhiTrung(BuocLamSach):
    """Loai ban ghi gui lap: cung khoa va roi vao cung mot cua so thoi gian, giu ban ghi dau."""

    khoa_thong_ke = "ban_ghi_trung"

    def danh_dau_trung(self, df: pd.DataFrame) -> pd.Series:
        """Danh dau dong trung (True), dong dau tien moi nhom la False.

        Tham so:
            df: bang da chuyen kieu, sap theo thoi gian.

        Tra ve:
            Cot logic cung chi so voi df.
        """
        tham_so = self._cau_hinh["ban_ghi_trung"]
        cot_tg = tham_so["cot_thoi_gian"]
        khoa = df[tham_so["khoa"]].assign(_cua_so=df[cot_tg].dt.floor(tham_so["cua_so"]))
        return khoa.duplicated(keep="first")

    def ap_dung(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Sap bang theo thoi gian roi bo cac dong trung.

        Tham so:
            df: bang dau vao da chuyen kieu.

        Tra ve:
            Cap (bang moi, so dong trung da bo).
        """
        tham_so = self._cau_hinh["ban_ghi_trung"]
        kiem_tra_cot(df, tham_so["khoa"] + [tham_so["cot_thoi_gian"]], "du lieu lam sach")
        cot_sap = [tham_so["cot_thoi_gian"]] + (["_id"] if "_id" in df.columns else [])
        da_sap = df.sort_values(cot_sap, kind="stable")
        trung = self.danh_dau_trung(da_sap)
        self.dong_bi_loai = int(trung.sum())
        nhat_ky.info("  loai trung: bo %d dong (khoa %s, cua so %s)", self.dong_bi_loai,
                     tham_so["khoa"], tham_so["cua_so"])
        return da_sap[~trung], self.dong_bi_loai


class BaoCaoLamSach:
    """Ghi so o/dong da xu ly cua tung loai khuyet tat va so dong vao/ra."""

    KHOA: ClassVar[tuple[str, ...]] = (
        "gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa")

    def __init__(self, so_dong_vao: int) -> None:
        """Tao bao cao rong.

        Tham so:
            so_dong_vao: so dong cua bang truoc lam sach.

        Tra ve:
            None.
        """
        self.so_dong_vao = so_dong_vao
        self.so_dong_ra = so_dong_vao
        self._dem = {khoa: 0 for khoa in self.KHOA}
        self.dong_bi_loai: dict[str, int] = {}

    def ghi(self, buoc: BuocLamSach, so_luong: int, so_dong_sau: int) -> None:
        """Ghi ket qua cua mot buoc.

        Tham so:
            buoc: buoc vua chay.
            so_luong: so o hoac so dong buoc da xu ly.
            so_dong_sau: so dong cua bang sau buoc.

        Tra ve:
            None.
        """
        self._dem[buoc.khoa_thong_ke] += so_luong
        if buoc.dong_bi_loai:
            self.dong_bi_loai[buoc.khoa_thong_ke] = buoc.dong_bi_loai
        self.so_dong_ra = so_dong_sau

    def __getitem__(self, khoa: str) -> int:
        return self._dem[khoa]

    def thanh_tu_dien(self) -> dict[str, int]:
        """Tra ve tu dien bon khoa theo dung thu tu yeu cau.

        Tham so:
            (khong co)

        Tra ve:
            Tu dien {ten khuyet tat: so nguyen}.
        """
        return {khoa: int(self[khoa]) for khoa in self.KHOA}


class BoLamSach:
    """Chay lan luot cac buoc lam sach tren mot ban sao cua du lieu va lap bao cao."""

    def __init__(self, cau_hinh: CauHinh, cac_buoc: list[BuocLamSach] | None = None) -> None:
        """Tao bo lam sach.

        Tham so:
            cau_hinh: cau hinh cua du an.
            cac_buoc: danh sach buoc theo thu tu chay; mac dinh la bon buoc chuan.

        Tra ve:
            None.
        """
        self._cau_hinh = cau_hinh
        self._cac_buoc = cac_buoc if cac_buoc is not None else [
            ChuyenKieuDuLieu(cau_hinh), ChuanHoaDanhMuc(cau_hinh),
            XuLyGiaTriThieu(cau_hinh), LoaiBanGhiTrung(cau_hinh),
        ]

    def __len__(self) -> int:
        return len(self._cac_buoc)

    def __iter__(self) -> Iterator[BuocLamSach]:
        return iter(self._cac_buoc)

    def __repr__(self) -> str:
        return f"BoLamSach({len(self)} buoc: {[type(b).__name__ for b in self]})"

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        if df.empty:
            raise DuLieuRongError("Bang du lieu dau vao khong co dong nao")
        kiem_tra_cot(df, self._cau_hinh["cot_bat_buoc"], "du lieu dau vao")

    def _kiem_tra_cot_toan_thieu(self, df: pd.DataFrame) -> None:
        for ten_cot in self._cau_hinh["cot_bat_buoc"]:
            if df[ten_cot].isna().all():
                raise CotToanGiaTriThieuError(
                    f"Cot bat buoc '{ten_cot}' khong co gia tri hop le nao")

    def lam_sach(self, df: pd.DataFrame) -> tuple[pd.DataFrame, BaoCaoLamSach]:
        """Chay moi buoc lam sach.

        Tham so:
            df: bang du lieu tho (khong bi sua).

        Tra ve:
            Cap (bang sach co chi so 0..n-1, bao cao lam sach).

        Ngoai le:
            DuLieuRongError: khi df khong co dong nao.
            ThieuCotError: khi df thieu cot bat buoc.
            CotToanGiaTriThieuError: khi cot bat buoc khong con gia tri hop le nao.
        """
        self._kiem_tra_dau_vao(df)
        bao_cao = BaoCaoLamSach(len(df))
        ket_qua = df.copy()
        nhat_ky.info("Lam sach: bat dau voi %d dong, %d cot", len(df), df.shape[1])
        for buoc in self:
            ket_qua, so_luong = buoc.ap_dung(ket_qua)
            bao_cao.ghi(buoc, so_luong, len(ket_qua))
            if isinstance(buoc, ChuyenKieuDuLieu):
                self._kiem_tra_cot_toan_thieu(ket_qua)
        nhat_ky.info("Lam sach: %d dong vao, %d dong ra, dong bi loai theo ly do: %s",
                     bao_cao.so_dong_vao, bao_cao.so_dong_ra, bao_cao.dong_bi_loai)
        return ket_qua.reset_index(drop=True), bao_cao


class DoLuongLoi:
    """Do muc do tung khuyet tat tren bang tho, theo cot va theo thang, de bao cao va ve bieu do."""

    def __init__(self, truoc: pd.DataFrame, cau_hinh: CauHinh) -> None:
        """Tao bo do luong tu bang tho.

        Tham so:
            truoc: bang du lieu tho (khong bi sua).
            cau_hinh: cau hinh cua du an.

        Tra ve:
            None.

        Ngoai le:
            DuLieuRongError: khi truoc khong co dong nao.
        """
        if truoc.empty:
            raise DuLieuRongError("Bang du lieu tho khong co dong nao")
        self._truoc = truoc
        self._cau_hinh = cau_hinh
        self._bo_chuyen_kieu = ChuyenKieuDuLieu(cau_hinh)
        self._da_chuyen_kieu = self._bo_chuyen_kieu.ap_dung(truoc)[0]

    @property
    def so_dong(self) -> int:
        """So dong cua bang tho."""
        return len(self._truoc)

    def bang_loi_theo_cot(self, sau: pd.DataFrame) -> pd.DataFrame:
        """Lap bang so o thieu (truoc, sau) va so o sai kieu cho moi cot cua bang tho.

        Tham so:
            sau: bang da lam sach.

        Tra ve:
            Bang cot: cot, so_o_thieu_truoc, ty_le_thieu_truoc_pt, so_o_thieu_sau,
            so_o_sai_kieu.
        """
        dong = []
        for ten_cot in self._truoc.columns:
            thieu = int(_lam_trong_thanh_thieu(self._truoc[ten_cot]).isna().sum())
            thieu_sau = int(sau[ten_cot].isna().sum()) if ten_cot in sau.columns else 0
            dong.append({
                "cot": ten_cot,
                "so_o_thieu_truoc": thieu,
                "ty_le_thieu_truoc_pt": round(thieu / self.so_dong * 100, 2),
                "so_o_thieu_sau": thieu_sau,
                "so_o_sai_kieu": self._bo_chuyen_kieu.so_sai_theo_cot.get(ten_cot, 0),
            })
        return pd.DataFrame(dong)

    def toc_do_tho(self) -> pd.Series:
        """Cot toc do tho chuyen sang so, chua loai gia tri ngoai mien.

        Tham so:
            (khong co)

        Tra ve:
            Cot so thuc; o khong doc duoc thanh NaN.
        """
        cot = self._cau_hinh["phan_tich"]["cot_toc_do"]
        return pd.to_numeric(_lam_trong_thanh_thieu(self._truoc[cot]), errors="coerce")

    def trung_theo_thang(self) -> pd.DataFrame:
        """Dem ban ghi trung theo thang cua cot thoi gian.

        Tham so:
            (khong co)

        Tra ve:
            Bang cot: thang, so_ban_ghi, so_ban_ghi_trung, ty_le_trung_pt.
        """
        tham_so = self._cau_hinh["ban_ghi_trung"]
        cot_tg = tham_so["cot_thoi_gian"]
        bang = self._da_chuyen_kieu.dropna(subset=tham_so["khoa"] + [cot_tg])
        bang = bang.sort_values(cot_tg, kind="stable")
        trung = LoaiBanGhiTrung(self._cau_hinh).danh_dau_trung(bang)
        thang = bang[cot_tg].dt.strftime("%Y-%m")
        ket_qua = pd.DataFrame({"thang": thang, "trung": trung}).groupby("thang")["trung"].agg(
            so_ban_ghi="size", so_ban_ghi_trung="sum").reset_index()
        ket_qua["ty_le_trung_pt"] = (
            ket_qua["so_ban_ghi_trung"] / ket_qua["so_ban_ghi"] * 100).round(2)
        return ket_qua

    def so_gia_tri_danh_muc(self, sau: pd.DataFrame) -> pd.DataFrame:
        """So gia tri khac nhau cua cac cot danh muc truoc va sau chuan hoa.

        Tham so:
            sau: bang da lam sach.

        Tra ve:
            Bang cot: cot, so_gia_tri_truoc, so_gia_tri_sau.
        """
        tham_so = self._cau_hinh["chuan_hoa_danh_muc"]
        cac_cot = [c for c in tham_so["cot_ten"] + [tham_so["cot_loai"]]
                   if c in self._truoc.columns and c in sau.columns]
        return pd.DataFrame([{
            "cot": c,
            "so_gia_tri_truoc": int(self._truoc[c].nunique()),
            "so_gia_tri_sau": int(sau[c].nunique()),
        } for c in cac_cot])

    def dem_loai_tho(self) -> pd.Series:
        """Dem so ban ghi theo tung gia tri goc cua cot loai, sap giam dan.

        Tham so:
            (khong co)

        Tra ve:
            Series {gia tri goc: so ban ghi}.
        """
        cot = self._cau_hinh["chuan_hoa_danh_muc"]["cot_loai"]
        return self._truoc[cot].fillna("(thieu)").value_counts()


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu tho: chuyen kieu, chuan hoa danh muc, xu ly thieu, bo trung.

    Tham so:
        df: bang du lieu tho tu nap_du_lieu; khong bi sua.

    Tra ve:
        Bang moi da lam sach; goi hai lan tren cung df cho cung ket qua.

    Ngoai le:
        DuLieuRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot bat buoc.
        CotToanGiaTriThieuError: khi cot bat buoc toan gia tri thieu.
    """
    return BoLamSach(CauHinh.mac_dinh()).lam_sach(df)[0]


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Dem so o/dong da xu ly cho tung loai khuyet tat giua bang truoc va sau lam sach.

    Tham so:
        truoc: bang du lieu tho.
        sau: bang ket qua lam_sach(truoc).

    Tra ve:
        Tu dien bon khoa gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        KhongKhopError: khi `sau` khong phai ket qua lam sach cua `truoc`.
        DuLieuRongError, ThieuCotError, CotToanGiaTriThieuError: nhu lam_sach.
    """
    ket_qua, bao_cao = BoLamSach(CauHinh.mac_dinh()).lam_sach(truoc)
    if len(ket_qua) != len(sau) or list(ket_qua.columns) != list(sau.columns):
        raise KhongKhopError(
            f"Bang 'sau' ({len(sau)} dong) khong khop ket qua lam sach 'truoc' "
            f"({len(ket_qua)} dong)")
    return bao_cao.thanh_tu_dien()
