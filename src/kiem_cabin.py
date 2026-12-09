"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    O_TICK = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue                                   # synthetic: không có người thật, không cần phiếu
        f, cid, pid = r["file"], r["consent_id"].strip(), r["person_id"]
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật của {pid} không có consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p["person_id"] != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} là phiếu của {p['person_id']}, clip của {pid}")
            continue
        loi = []
        thieu = [k for k in O_TICK if p.get(k, "").strip() != "1"]
        if thieu:
            loi.append("thiếu tick " + ",".join(thieu))
        if p["nguoi_tick"] != "nguoi_tham_gia":
            loi.append(f"người tick = {p['nguoi_tick']} (không tự nguyện)")
        if p["trang_thai"] == "da_rut":
            loi.append(f"đã rút {p.get('ngay_rut', '')}".strip())
        if loi:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", f"{cid}: " + "; ".join(loi))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    nguon = {r["file"]: r for r in L["manifest"]}
    # a) synthetic trong test
    for f, split in L["chia_tap"].items():
        r = nguon.get(f)
        if r and r["source"] != "real" and split == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", "dữ liệu synthetic nằm trong tập test")
    # a) rò rỉ người giữa train và test
    tap = defaultdict(lambda: defaultdict(list))       # person_id -> split -> [file]
    for f, split in L["chia_tap"].items():
        r = nguon.get(f)
        if r and r["person_id"]:
            tap[r["person_id"]][split].append(f)
    for pid, theo_tap in sorted(tap.items()):
        if "train" in theo_tap and "test" in theo_tap:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có clip ở train ({len(theo_tap['train'])}) và test: " + ",".join(theo_tap["test"]))
    # b) ma trận phủ: clip thật theo (phụ kiện, ánh sáng)
    mt = L["muc_tieu"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        pk = L["nguoi"].get(r["person_id"], {}).get("phu_kien", "")
        dem[(pk, r["light"])] += 1
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = dem[(pk, light)]
            if n < mt["muc_tieu_moi_o"]:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {light}: {n} clip thật < mục tiêu {mt['muc_tieu_moi_o']}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # sự kiện -> (nhóm nhãn frame, giá trị tương ứng)
    NHAN_SU_KIEN = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip in sorted(set(L["frames"]) | set(L["events"])):
        fr = L["frames"].get(clip, [])
        so = [int(r["frame"]) for r in fr]
        theo_frame = {int(r["frame"]): r for r in fr}
        # nhãn frame ngoài tập giá trị (kể cả để trống)
        for nhom, hop_le in GIA_TRI.items():
            sai = defaultdict(list)
            for r in fr:
                if r[nhom] not in hop_le:
                    sai[r[nhom]].append(int(r["frame"]))
            for gt, fs in sai.items():
                for a, b in gop_frame(fs):
                    flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                         f"{nhom}='{gt}' không thuộc {hop_le}")
        # sự kiện, chuẩn hoá start/end (end < start đã có cờ riêng ở dms_bang_su_kien)
        evs = []
        for e in L["events"].get(clip, []):
            s, t = sorted((int(e["start"]), int(e["end"])))
            evs.append((e["event"], s, t, e["row"]))
        # a) sự kiện đối chiếu nhãn frame
        for ten, s, t, row in evs:
            if ten not in NHAN_SU_KIEN:
                flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"dòng {row}: sự kiện '{ten}' không thuộc {SU_KIEN}")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue                               # đã cờ su_kien_qua_ngan: sự kiện sẽ bị xoá
            nhom, gt = NHAN_SU_KIEN[ten]
            trong =[theo_frame[f] for f in range(s, t + 1) if f in theo_frame]
            if ten == "eyes_closed":
                mo = [int(r["frame"]) for r in trong if r["eye"] == "open"]
                for a, b in gop_frame(mo):
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: trong eyes_closed {s}-{t} có eye=open")
            else:
                khop_nhan = sum(r[nhom] == gt for r in trong)
                if khop_nhan * 2 < t - s + 1:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {row}: {ten} {t-s+1} frame nhưng chỉ {khop_nhan} frame {nhom}={gt}")
        # a') hai sự kiện cùng loại chồng nhau
        for i in range(len(evs)):
            for j in range(i + 1, len(evs)):
                (t1, s1, e1, r1), (t2, s2, e2, r2) = evs[i], evs[j]
                a, b = max(s1, s2), min(e1, e2)
                if t1 == t2 and a <= b:
                    flag("dms", clip, f"{a}-{b}", "chong_lan", "cao", "DMS",
                         f"dòng {r1} và {r2}: hai sự kiện {t1} chồng nhau {b-a+1} frame")
        # b) đoạn nhãn frame đủ dài mà thiếu sự kiện
        for ten, (nhom, gt) in NHAN_SU_KIEN.items():
            for i0, i1 in runs([r[nhom] == gt for r in fr]):
                a, b = so[i0], so[i1]
                n = b - a + 1
                if n < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = max((max(0, min(b, t) - max(a, s) + 1) for te, s, t, _ in evs if te == ten), default=0)
                if phu * 2 < n:
                    flag("dms", clip, f"{a}-{b}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{nhom}={gt} liên tục {n} frame nhưng không có sự kiện {ten} (phủ {phu})")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    TI_LE, DOAN_TOI_THIEU = 0.45, 5
    for clip, fr in L["frames"].items():
        so = [int(r["frame"]) for r in fr]
        ear = {m: [] for m in EAR_DIEM}
        for f in so:
            diem = diem_dung_duoc(L, clip, f)
            for m in EAR_DIEM:
                ear[m].append(ear_mat(diem, m))
        doan = []                                      # (start, end, mắt, ear trung bình, mức mở)
        for m, ds in ear.items():
            mo = [v for v, r in zip(ds, fr) if r["eye"] == "open" and v is not None]
            if not mo:
                continue
            muc_mo = statistics.median(mo)
            thap = [r["eye"] == "open" and v is not None and v < TI_LE * muc_mo for v, r in zip(ds, fr)]
            for i0, i1 in runs(thap):
                if so[i1] - so[i0] + 1 >= DOAN_TOI_THIEU:
                    tb = statistics.mean(ds[i0:i1 + 1])
                    doan.append((so[i0], so[i1], m, tb, muc_mo))
        # gộp đoạn hai mắt chồng nhau thành một câu hỏi
        doan.sort()
        gop = []
        for a, b, m, tb, mm in doan:
            if gop and a <= gop[-1][1]:
                gop[-1][1] = max(gop[-1][1], b); gop[-1][2].append(f"{m} EAR~{tb:.2f}/mở {mm:.2f}")
            else:
                gop.append([a, b, [f"{m} EAR~{tb:.2f}/mở {mm:.2f}"]])
        for a, b, mo_ta in gop:
            flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "DMS × Bài 3",
                 "eye=open nhưng EAR < 45% mức mở của clip: " + "; ".join(mo_ta) + " -> nhãn sai hay điểm sai?")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    CAP_TRAI_PHAI = [("mattrai", "matphai"), ("longmaytrai", "longmayphai")]
    loi = defaultdict(list)                            # (clip, quy_tac, chi_tiet) -> [frame]
    for (clip, f), rows in L["diem"].items():
        theo_group = defaultdict(list)
        for p in rows:
            theo_group[p["group"]].append(p)
        for g, ps in theo_group.items():
            dem = Counter(int(p["point_id"]) for p in ps)
            for pid, n in sorted(dem.items()):
                if n > 1:
                    loi[(clip, "trung_point_id", f"group {g}: Point ID {pid} lặp {n} lần")].append(f)
            co = set(dem)
            for sk, ids in SKELETON.items():
                if not co & set(ids):
                    loi[(clip, "thieu_skeleton", f"group {g}: thiếu hẳn skeleton {sk}")].append(f)
            for p in ps:
                if p["occluded"] == "1" and p["outside"] == "1":
                    loi[(clip, "occ_va_out", f"group {g}: điểm {p['point_id']} vừa occluded vừa outside")].append(f)
            xy = defaultdict(list)                     # skeleton (theo point_id) -> [x]
            for p in ps:
                if p["x"] != "" and p["outside"] == "0":
                    for sk, ids in SKELETON.items():
                        if int(p["point_id"]) in ids:
                            xy[sk].append(float(p["x"]))
            dao = [f"{trai}/{phai}" for trai, phai in CAP_TRAI_PHAI
                   if xy[trai] and xy[phai] and statistics.mean(xy[trai]) >= statistics.mean(xy[phai])]
            if dao:
                loi[(clip, "dao_trai_phai", f"group {g}: đảo {', '.join(dao)} — trái/phải phải theo ảnh")].append(f)
    for (clip, qt, ct), fs in sorted(loi.items()):
        for a, b in gop_frame(fs):
            flag("dms", clip, f"{a}-{b}", qt, "cao", "Bài 3", ct)

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    ten = L["ten_lop"]
    co_anh = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}

    def ve(a, wh):
        """Mặt nạ nhị phân (numpy bool) từ segmentation polygon của COCO."""
        img = Image.new("1", wh, 0)
        d = ImageDraw.Draw(img)
        for poly in a.get("segmentation") or []:
            if isinstance(poly, list) and len(poly) >= 6:
                d.polygon(poly, fill=1)
        return np.array(img, dtype=bool)

    for img_id, anns in L["anh"].items():
        wh = co_anh.get(img_id)
        if wh is None:
            continue
        nguoi = [a for a in anns if ten[a["category_id"]] == "person"]
        day = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        mask = {a["id"]: ve(a, wh) for a in day}
        # 1) belt=fastened mà ghế đó không có mặt nạ dây chéo
        ghe_co_cheo = {a.get("attributes", {}).get("seat") for a in day
                       if a.get("attributes", {}).get("part") == "diagonal" and mask[a["id"]].any()}
        ghe_co_nguoi = {p.get("attributes", {}).get("seat") for p in nguoi}

        def cheo_mo_coi_trong_box(p):
            """Mặt nạ dây chéo của ghế không có người, nằm phần lớn trong box của p
            -> mặt nạ có, nhưng seat lệch: câu hỏi về seat, không phải thiếu mặt nạ."""
            x, y, w, h = (int(v) for v in p["bbox"])
            for a in day:
                at = a.get("attributes", {})
                m = mask[a["id"]]
                if at.get("part") != "diagonal" or at.get("seat") in ghe_co_nguoi or not m.any():
                    continue
                if m[max(y, 0):y + h + 1, max(x, 0):x + w + 1].sum() >= 0.5 * m.sum():
                    return a
            return None

        for p in nguoi:
            at = p.get("attributes", {})
            if (at.get("belt") == "fastened" and at.get("seat") not in ghe_co_cheo
                    and cheo_mo_coi_trong_box(p) is None):
                flag("oms", img_id, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {at.get('seat')} belt=fastened nhưng không có mặt nạ part=diagonal")
        # 2) cổ tay Visible nằm trong mặt nạ dây chéo
        for a in day:
            if a.get("attributes", {}).get("part") != "diagonal":
                continue
            m = mask[a["id"]]
            for p in nguoi:
                trong = []
                for diem in (10, 11):
                    r = L["pose"].get(p["id"], {}).get(diem)
                    if not r or r["x"] == "" or r["occluded"] != "0" or r["outside"] != "0":
                        continue
                    x, y = int(float(r["x"])), int(float(r["y"]))
                    if 0 <= x < wh[0] and 0 <= y < wh[1] and m[y, x]:
                        trong.append(diem)
                if trong:
                    flag("oms", img_id, f"ann={a['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"cổ tay {trong} của person {p['id']} nằm trong mặt nạ dây chéo "
                         f"{a.get('attributes', {}).get('seat')} (chỉ tô pixel nhìn thấy)")
        # 3) hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(day)):
            for j in range(i + 1, len(day)):
                m1, m2 = mask[day[i]["id"]], mask[day[j]["id"]]
                nho = min(m1.sum(), m2.sum())
                if nho == 0:
                    continue
                giao = np.logical_and(m1, m2).sum()
                if giao > 0.3 * nho:
                    flag("oms", img_id, f"ann={day[i]['id']};{day[j]['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ trùng {giao / nho:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img_id, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            vt = f"ann={p['id']}"
            pose = L["pose"].get(p["id"], {})
            if not pose:
                flag("oms", img_id, vt, "thieu_pose", "cao", "Bài 4", "person không có skeleton pose nào")
                continue
            occ_out = sorted(d for d, r in pose.items() if r["occluded"] == "1" and r["outside"] == "1")
            if occ_out:
                flag("oms", img_id, vt, "pose_occ_out", "cao", "Bài 4",
                     f"điểm {occ_out} vừa occluded vừa outside")
            thay = {d for d, r in pose.items() if r["x"] != "" and r["occluded"] == "0" and r["outside"] == "0"}
            scope = {r.get("scope", "") for r in pose.values()}
            if (len(thay) < NGUONG_POSE_VISIBLE and thay & set(MOC_DAU)
                    and "UNCERTAIN_SCOPE" not in scope):
                flag("oms", img_id, vt, "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {len(thay)}/17 điểm Visible mà không ghi UNCERTAIN_SCOPE")
            xy = {d: float(r["x"]) for d, r in pose.items() if r["x"] != "" and r["outside"] == "0"}
            dao = [f"x({l})>=x({r})" for r, l in ((6, 7), (12, 13)) if r in xy and l in xy and xy[l] >= xy[r]]
            if dao:
                flag("oms", img_id, vt, "pose_dao_lr", "cao", "Bài 4",
                     "L/R đảo (L = trái ảnh = số lẻ): " + ", ".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    # hoso_thieu_phieu_co_ban đã được thay bằng todo1_hoso_phieu (README: bỏ lời gọi sau khi làm TODO-1)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
