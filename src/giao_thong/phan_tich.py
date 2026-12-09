"""Lop va ham tong hop so lieu toc do va tra loi cau hoi phan tich."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuRongError, kiem_tra_cot


class PhanTichTocDo:
    """Tinh cac chi so toc do va ty le un tac tren bang da lam sach, theo nhom hoac theo gio."""

    def __init__(self, df: pd.DataFrame, cau_hinh: CauHinh) -> None:
        """Tao doi tuong phan tich tu bang da lam sach.

        Tham so:
            df: bang da lam sach (khong bi sua).
            cau_hinh: cau hinh chua muc 'phan_tich'.

        Tra ve:
            None.

        Ngoai le:
            DuLieuRongError: khi df khong co dong nao.
            ThieuCotError: khi df thieu cot toc do hoac cot thoi gian.
        """
        self._tham_so = cau_hinh["phan_tich"]
        self._cot_tg = cau_hinh["ban_ghi_trung"]["cot_thoi_gian"]
        if df.empty:
            raise DuLieuRongError("Bang dua vao phan tich khong co dong nao")
        kiem_tra_cot(df, [self._tham_so["cot_toc_do"], self._cot_tg], "du lieu phan tich")
        self._df = self._them_cot_dan_xuat(df)

    def _them_cot_dan_xuat(self, df: pd.DataFrame) -> pd.DataFrame:
        thoi_gian = pd.to_datetime(df[self._cot_tg])
        gio = thoi_gian.dt.hour.to_numpy()
        cao_diem = np.zeros(len(df), dtype=bool)
        for bat_dau, ket_thuc in self._tham_so["gio_cao_diem"]:
            cao_diem |= (gio >= bat_dau) & (gio < ket_thuc)
        toc_do = df[self._tham_so["cot_toc_do"]].astype(float).to_numpy()
        return df.assign(
            gio=gio,
            la_cao_diem=cao_diem,
            la_un_tac=toc_do < self._tham_so["nguong_un_tac"],
        )

    def __len__(self) -> int:
        return len(self._df)

    def __repr__(self) -> str:
        return f"PhanTichTocDo(so_dong={len(self)}, nguong_un_tac={self.nguong_un_tac})"

    @property
    def nguong_un_tac(self) -> float:
        """Nguong toc do (km/h) duoi muc nay thi coi la un tac."""
        return float(self._tham_so["nguong_un_tac"])

    @property
    def du_lieu(self) -> pd.DataFrame:
        """Bang da them cac cot dan xuat gio, la_cao_diem, la_un_tac."""
        return self._df

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu toc do theo cac cot duoc chi dinh.

        Tham so:
            theo: danh sach ten cot dung de nhom (co the la cot dan xuat nhu 'gio').

        Tra ve:
            Bang moi, moi dong la mot nhom, kem so ban ghi, trung binh, trung vi, phan vi 25/75,
            do lech chuan cua toc do va ty le un tac (%).

        Ngoai le:
            ThieuCotError: khi mot ten cot trong `theo` khong co trong du lieu.
        """
        kiem_tra_cot(self._df, list(theo), "du lieu phan tich")
        cot_toc_do = self._tham_so["cot_toc_do"]
        nhom = self._df.groupby(list(theo), observed=True, sort=True)
        ket_qua = nhom[cot_toc_do].agg(
            so_ban_ghi="size", toc_do_tb="mean", toc_do_trung_vi="median",
            toc_do_p25=lambda s: float(np.percentile(s, 25)),
            toc_do_p75=lambda s: float(np.percentile(s, 75)),
            do_lech_chuan="std",
        )
        ket_qua["ty_le_un_tac_pt"] = nhom["la_un_tac"].mean() * 100
        return ket_qua.round(2).reset_index()

    @staticmethod
    def _loc_nhom_du_lon(bang: pd.DataFrame, toi_thieu: int) -> pd.DataFrame:
        """Giu cac nhom co it nhat `toi_thieu` ban ghi; neu khong nhom nao du thi giu ca bang."""
        du_lon = bang[bang["so_ban_ghi"] >= toi_thieu]
        return du_lon if not du_lon.empty else bang

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Tra loi cau hoi phan tich bang cac con so cu the.

        Tham so:
            (khong co)

        Tra ve:
            Tu dien gom toc do trung vi trong/ngoai cao diem, muc giam (%), khung gio un tac
            nhat, ty le un tac cua khung gio do, cap duong cham nhat va toc do trung vi cua no.
        """
        cot_toc_do = self._tham_so["cot_toc_do"]
        toi_thieu = self._tham_so["so_ban_ghi_toi_thieu"]
        trung_vi = self._df.groupby("la_cao_diem")[cot_toc_do].median()
        trong = float(trung_vi.get(True, np.nan))
        ngoai = float(trung_vi.get(False, np.nan))
        muc_giam = (ngoai - trong) / ngoai * 100 if ngoai else np.nan

        theo_gio = self._loc_nhom_du_lon(self.tong_hop(["gio"]), toi_thieu)
        dong_gio = theo_gio.sort_values(["ty_le_un_tac_pt", "gio"], ascending=[False, True]).iloc[0]

        ket_qua: dict[str, object] = {
            "toc_do_trung_vi_cao_diem_kmh": round(trong, 2),
            "toc_do_trung_vi_ngoai_cao_diem_kmh": round(ngoai, 2),
            "muc_giam_toc_do_cao_diem_pt": round(float(muc_giam), 2),
            "gio_un_tac_nhat": int(dong_gio["gio"]),
            "ty_le_un_tac_gio_do_pt": float(dong_gio["ty_le_un_tac_pt"]),
            "ty_le_un_tac_chung_pt": round(float(self._df["la_un_tac"].mean() * 100), 2),
        }
        cot_cap = self._tham_so["cot_cap_duong"]
        if cot_cap in self._df.columns:
            theo_cap = self._loc_nhom_du_lon(self.tong_hop([cot_cap]), toi_thieu)
            dong_cap = theo_cap.sort_values(["toc_do_trung_vi", cot_cap]).iloc[0]
            ket_qua["cap_duong_cham_nhat"] = int(dong_cap[cot_cap])
            ket_qua["toc_do_trung_vi_cap_cham_nhat_kmh"] = float(dong_cap["toc_do_trung_vi"])
        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
        DuLieuRongError: khi df khong co dong nao.
    """
    return PhanTichTocDo(df, CauHinh.mac_dinh()).tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich tu bang da lam sach.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien {ten chi so: gia tri} tra loi tung phan cua cau hoi.

    Ngoai le:
        DuLieuRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot toc do hoac cot thoi gian.
    """
    return PhanTichTocDo(df, CauHinh.mac_dinh()).tra_loi_cau_hoi()
