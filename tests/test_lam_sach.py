"""Kiem thu ham lam_sach va thong_ke_lam_sach."""

import pandas as pd
import pytest

from giao_thong import lam_sach, thong_ke_lam_sach
from giao_thong.lam_sach import ChuanHoaDanhMuc, ChuyenKieuDuLieu
from giao_thong.lop_co_so import (
    CotToanGiaTriThieuError,
    DuLieuRongError,
    KhongKhopError,
    ThieuCotError,
)


def test_lam_sach_truong_hop_thuong(bang_tho: pd.DataFrame) -> None:
    sau = lam_sach(bang_tho)
    assert len(sau) == 5
    assert sorted(sau["_id"].tolist()) == [0, 2, 4, 5, 8]
    assert sau["velocity"].notna().all() and sau["max_velocity"].notna().all()
    assert set(sau["street_name"]) == {"Quốc Lộ 1", "Bàu Cát", "Khong ro"}
    assert set(sau["street_type"]) == {"trunk", "primary", "khac"}
    assert str(sau["updated_at"].dt.tz) == "Asia/Ho_Chi_Minh"


def test_lam_sach_khong_sua_dau_vao_va_on_dinh(bang_tho: pd.DataFrame) -> None:
    ban_sao = bang_tho.copy()
    lan_1 = lam_sach(bang_tho)
    lan_2 = lam_sach(bang_tho)
    pd.testing.assert_frame_equal(bang_tho, ban_sao)
    pd.testing.assert_frame_equal(lan_1, lan_2)


def test_lam_sach_bang_rong(bang_tho: pd.DataFrame) -> None:
    with pytest.raises(DuLieuRongError):
        lam_sach(bang_tho.iloc[0:0])


def test_lam_sach_thieu_cot_bat_buoc(bang_tho: pd.DataFrame) -> None:
    with pytest.raises(ThieuCotError):
        lam_sach(bang_tho.drop(columns=["velocity"]))


def test_lam_sach_cot_toan_gia_tri_thieu(bang_tho: pd.DataFrame) -> None:
    with pytest.raises(CotToanGiaTriThieuError):
        lam_sach(bang_tho.assign(velocity=None))


def test_lam_sach_tach_so_bang_bieu_thuc_chinh_quy() -> None:
    ket_qua = ChuyenKieuDuLieu.tach_so(pd.Series(["20 km/h", "toc do 12,5", "khong ro", None]))
    assert ket_qua.iloc[0] == 20.0 and ket_qua.iloc[1] == 12.5
    assert ket_qua.iloc[2:].isna().all()


def test_lam_sach_chuan_hoa_chuoi_khoang_trang() -> None:
    assert ChuanHoaDanhMuc.chuan_hoa_chuoi("  Bàu   Cát ") == "Bàu Cát"
    assert ChuanHoaDanhMuc.chuan_hoa_chuoi("   ") is None


def test_thong_ke_lam_sach_bat_bien_voi_dap_an_tinh_tay(bang_tho: pd.DataFrame,
                                                       bang_sach: pd.DataFrame) -> None:
    # Dap an tinh tay: xem tests/du_lieu_mau/DAP_AN.md
    assert thong_ke_lam_sach(bang_tho, bang_sach) == {
        "gia_tri_thieu": 13, "ban_ghi_trung": 1, "kieu_sai": 3, "danh_muc_chuan_hoa": 4,
    }


def test_thong_ke_lam_sach_bang_sau_khong_khop(bang_tho: pd.DataFrame,
                                              bang_sach: pd.DataFrame) -> None:
    with pytest.raises(KhongKhopError):
        thong_ke_lam_sach(bang_tho, bang_sach.iloc[:2])


def test_thong_ke_lam_sach_bang_rong(bang_tho: pd.DataFrame) -> None:
    with pytest.raises(DuLieuRongError):
        thong_ke_lam_sach(bang_tho.iloc[0:0], bang_tho.iloc[0:0])
