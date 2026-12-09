"""Kiem thu ham ve_bieu_do va bo bieu do khuyet tat."""

from pathlib import Path

import pandas as pd
import pytest
from matplotlib.image import imread

from giao_thong import thong_ke_lam_sach, ve_bieu_do
from giao_thong.bieu_do import BoVeBieuDo
from giao_thong.cau_hinh import CauHinh
from giao_thong.lop_co_so import DuLieuRongError, ThieuCotError


def test_ve_bieu_do_tao_tep_png(bang_sach: pd.DataFrame, tmp_path: Path) -> None:
    cac_tep = ve_bieu_do(bang_sach, tmp_path)
    assert len(cac_tep) == 3
    for tep in cac_tep:
        assert tep.parent == tmp_path and tep.suffix == ".png"
        assert imread(tep).shape[1] >= 9 * 150  # rong 9 inch x 150 dpi


def test_ve_bieu_do_tao_thu_muc_chua_co(bang_sach: pd.DataFrame, tmp_path: Path) -> None:
    thu_muc = tmp_path / "a" / "b"
    cac_tep = ve_bieu_do(bang_sach, thu_muc)
    assert all(tep.is_file() for tep in cac_tep)


def test_ve_bieu_do_bang_rong(bang_sach: pd.DataFrame, tmp_path: Path) -> None:
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(bang_sach.iloc[0:0], tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_ve_bieu_do_thieu_cot_thoi_gian(bang_sach: pd.DataFrame, tmp_path: Path) -> None:
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_sach.drop(columns=["updated_at"]), tmp_path)


def test_ve_bieu_do_khuyet_tat_du_sau_hinh(bang_tho: pd.DataFrame, bang_sach: pd.DataFrame,
                                          tmp_path: Path) -> None:
    thong_ke = thong_ke_lam_sach(bang_tho, bang_sach)
    bo_ve = BoVeBieuDo.cho_khuyet_tat(bang_tho, bang_sach, thong_ke, CauHinh.mac_dinh())
    assert len(bo_ve) == 6
    cac_tep = bo_ve.luu_tat_ca(tmp_path)
    assert [t.name[:2] for t in cac_tep] == ["h4", "h5", "h6", "h7", "h8", "h9"]
