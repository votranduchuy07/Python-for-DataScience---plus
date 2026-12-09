"""Kiem thu ham tong_hop va tra_loi_cau_hoi."""

import pandas as pd
import pytest

from giao_thong import tong_hop, tra_loi_cau_hoi
from giao_thong.lop_co_so import DuLieuRongError, ThieuCotError


def test_tong_hop_theo_cap_duong(bang_sach: pd.DataFrame) -> None:
    bang = tong_hop(bang_sach, ["street_level"])
    assert bang["street_level"].tolist() == [1, 2, 4]
    assert bang["so_ban_ghi"].tolist() == [2, 2, 1]
    assert bang["toc_do_trung_vi"].tolist() == [37.5, 22.5, 5.0]
    assert bang["ty_le_un_tac_pt"].tolist() == [0.0, 0.0, 100.0]


def test_tong_hop_theo_cot_dan_xuat_gio(bang_sach: pd.DataFrame) -> None:
    bang = tong_hop(bang_sach, ["gio"])
    assert bang["gio"].tolist() == [7, 10, 11, 16, 18]
    assert bang["so_ban_ghi"].sum() == len(bang_sach)


def test_tong_hop_thieu_cot(bang_sach: pd.DataFrame) -> None:
    with pytest.raises(ThieuCotError):
        tong_hop(bang_sach, ["quan_huyen"])


def test_tong_hop_bang_rong(bang_sach: pd.DataFrame) -> None:
    with pytest.raises(DuLieuRongError):
        tong_hop(bang_sach.iloc[0:0], ["street_level"])


def test_tra_loi_cau_hoi_gia_tri_dung(bang_sach: pd.DataFrame) -> None:
    ket_qua = tra_loi_cau_hoi(bang_sach)
    assert ket_qua["toc_do_trung_vi_cao_diem_kmh"] == 25.0
    assert ket_qua["toc_do_trung_vi_ngoai_cao_diem_kmh"] == 32.5
    assert ket_qua["muc_giam_toc_do_cao_diem_pt"] == pytest.approx(23.08)
    assert ket_qua["gio_un_tac_nhat"] == 16
    assert ket_qua["cap_duong_cham_nhat"] == 4
    assert len(ket_qua) >= 3


def test_tra_loi_cau_hoi_bang_rong(bang_sach: pd.DataFrame) -> None:
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(bang_sach.iloc[0:0])


def test_tra_loi_cau_hoi_thieu_cot_toc_do(bang_sach: pd.DataFrame) -> None:
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(bang_sach.drop(columns=["velocity"]))
