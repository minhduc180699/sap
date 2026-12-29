#!/usr/bin/env python3
"""Kiểm tra dữ liệu YAML và biên dịch thành graph.json.

Chạy:  python3 build.py [thư-mục-dữ-liệu]
Có lỗi thì in lỗi, thoát mã 1 và không ghi graph.json.
"""
import json
import re
import sys
from pathlib import Path

import yaml

GOC = Path(__file__).resolve().parent
KIEN_THUC = GOC.parent.parent
TRUONG = {  # loại: (bắt buộc, tùy chọn)
    "y_tuong": ({"id", "ten", "giai_thich", "sinh_ra"}, set()),
    "van_de": ({"id", "hoi"}, {"giai_thich", "muc_de_thi", "giai_bang", "cho_y_tuong"}),
    "co_che": ({"id", "ten", "cach_chay", "duoc", "mat", "dich_vu", "doc_them"}, {"gay_ra", "khac_voi"}),
    "dich_vu": ({"ten", "ten_aws", "muc", "cong_dung"}, {"can_nho"}),
}
loi = []


class Loader(yaml.SafeLoader):
    """Báo lỗi khi trùng khóa (mặc định YAML lặng lẽ lấy giá trị cuối)."""

    def construct_mapping(self, node, deep=False):
        khoa = [self.construct_object(k, deep=True) for k, _ in node.value]
        for k in {k for k in khoa if khoa.count(k) > 1}:
            loi.append(f"{Path(node.start_mark.name).name}:{node.start_mark.line + 1}: trùng khóa '{k}'")
        return super().construct_mapping(node, deep)


def doc(path):
    with open(path, encoding="utf-8") as f:
        return yaml.load(f, Loader) or {}


def kiem_truong(loai, ten, d):
    bat_buoc, tuy_chon = TRUONG[loai]
    for k in sorted(bat_buoc):
        if not d.get(k):
            loi.append(f"{loai} {ten}: thiếu '{k}'")
    for k in sorted(set(d) - bat_buoc - tuy_chon):
        loi.append(f"{loai} {ten}: trường lạ '{k}'")


def kiem_nguon(ten, nguon):
    """nguon có dạng 'file.md > một phần tiêu đề'."""
    file, _, muc = (nguon or "").partition(" > ")
    p = KIEN_THUC / file
    if file.startswith("TIEU-LUAN"):
        loi.append(f"{ten}: không dùng tiểu luận làm nguồn ({file})")
    elif not file or not p.is_file():
        loi.append(f"{ten}: không có file nguồn '{file}'")
    elif not muc or not any(re.match(r"#+ ", l) and muc in l for l in p.read_text(encoding="utf-8").splitlines()):
        loi.append(f"{ten}: không thấy tiêu đề '{muc}' trong {file}")


def main():
    data = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else GOC
    de_thi = doc(data / "de-thi.yaml")
    dich_vu = doc(data / "dich-vu.yaml")["dich_vu"]
    nut = {"y_tuong": {}, "van_de": {}, "co_che": {}, "dich_vu": dich_vu}
    for f in sorted((data / "y-tuong").glob("*.yaml")):
        d = doc(f)
        for loai, ds in (("y_tuong", [d["y_tuong"]]), ("van_de", d.get("van_de", [])), ("co_che", d.get("co_che", []))):
            for n in ds:
                if any(n["id"] in nut[l] for l in nut):
                    loi.append(f"{f.name}: trùng id '{n['id']}'")
                nut[loai][n["id"]] = n
    for loai, ds in nut.items():
        for i, n in ds.items():
            kiem_truong(loai, i, n)

    canh = []

    def noi(tu, quan_he, den, loai_den, **them):
        if den not in nut[loai_den]:
            loi.append(f"{tu} --{quan_he}--> '{den}': không có {loai_den} này")
        canh.append({"tu": tu, "quan_he": quan_he, "den": den, **them})

    for i, n in nut["y_tuong"].items():
        for v in n.get("sinh_ra") or []:
            noi(i, "sinh_ra", v, "van_de")
    da_phu = set()
    for i, n in nut["van_de"].items():
        if bool(n.get("giai_bang")) == bool(n.get("cho_y_tuong")):
            loi.append(f"van_de {i}: cần đúng một trong hai: giai_bang hoặc cho_y_tuong")
        for c in n.get("giai_bang") or []:
            noi(i, "giai_bang", c, "co_che")
        for m in n.get("muc_de_thi") or []:
            if m not in de_thi["muc"]:
                loi.append(f"van_de {i}: không có mục đề thi '{m}'")
            da_phu.add(m)
    for i, n in nut["co_che"].items():
        kiem_nguon(f"co_che {i}", n.get("doc_them"))
        for v in n.get("gay_ra") or []:
            noi(i, "gay_ra", v, "van_de")
        for c, chu in (n.get("khac_voi") or {}).items():
            noi(i, "khac_voi", c, "co_che", chu=chu)
        for d, chu in (n.get("dich_vu") or {}).items():
            noi(i, "hien_thuc_boi", d, "dich_vu", chu=chu)
    chua_doi_chieu = 0
    for i, n in dich_vu.items():
        if n.get("muc") not in ("cot-loi", "tra-cuu"):
            loi.append(f"dich_vu {i}: muc phải là cot-loi hoặc tra-cuu")
        if n.get("ten_aws") not in de_thi["dich_vu"]:
            loi.append(f"dich_vu {i}: '{n.get('ten_aws')}' không có trong de-thi.yaml")
        for c in n.get("can_nho") or []:
            kiem_nguon(f"dich_vu {i}", c.get("nguon"))
            chua_doi_chieu += "kiem_tra" not in c

    # Mọi nút phải đi tới được từ một ý tưởng gốc
    ke = {}
    for c in canh:
        if c["quan_he"] != "khac_voi":
            ke.setdefault(c["tu"], []).append(c["den"])
    toi, hang = set(), list(nut["y_tuong"])
    while hang:
        x = hang.pop()
        if x not in toi:
            toi.add(x)
            hang += ke.get(x, [])
    for loai, ds in nut.items():
        for i, n in ds.items():
            if i not in toi and not (loai == "dich_vu" and n.get("muc") == "tra-cuu"):
                loi.append(f"{loai} {i}: nút mồ côi, không có đường từ ý tưởng gốc")

    chuyen = doc(data / "cau-chuyen.yaml").get("cau_chuyen", [])
    for ch in chuyen:
        for k, b in enumerate(ch["buoc"], 1):
            if b["co_che"] not in (nut["van_de"].get(b["van_de"], {}).get("giai_bang") or []):
                loi.append(f"cau_chuyen {ch['id']} bước {k}: '{b['van_de']}' không giải bằng '{b['co_che']}'")

    if loi:
        print(f"{len(loi)} LỖI, chưa ghi graph.json:")
        print("\n".join(f"  - {l}" for l in loi))
        return 1

    ds_nut = [{**n, "id": i, "loai": loai} for loai, ds in nut.items() for i, n in ds.items()]
    da_noi = {"sinh_ra", "giai_bang", "gay_ra", "khac_voi", "dich_vu"}  # đã nằm trong cạnh
    ds_nut = [{k: v for k, v in n.items() if k not in da_noi} for n in ds_nut]
    ra = {"nut": ds_nut, "canh": canh, "cau_chuyen": chuyen}
    (data / "graph.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")

    print("OK, đã ghi graph.json")
    print("  Nút:  " + ", ".join(f"{len(ds)} {l}" for l, ds in nut.items()) + f"; {len(canh)} mũi tên")
    print(f"  Phủ mục đề thi: {len(da_phu)}/{len(de_thi['muc'])}")
    for t in sorted({m.split('-')[0] for m in de_thi["muc"]}):
        ms = [m for m in de_thi["muc"] if m.startswith(t + "-")]
        print(f"    {t}: {sum(m in da_phu for m in ms)}/{len(ms)}")
    print(f"  Phủ dịch vụ:    {len({n['ten_aws'] for n in dich_vu.values()})}/{len(de_thi['dich_vu'])}")
    cho = [i for i, n in nut["van_de"].items() if n.get("cho_y_tuong")]
    print(f"  Vấn đề chờ ý tưởng khác: {', '.join(cho) or 'không'}")
    print(f"  Chi tiết cần nhớ chưa đối chiếu tài liệu AWS: {chua_doi_chieu}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
