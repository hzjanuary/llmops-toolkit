#!/usr/bin/env python3
"""Characterize offline lexical scoring with author-labeled synthetic examples."""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import unicodedata

# Synthetic project fixtures (MIT); no imported documents or user data.
# The gold label marks whether the original passage supports the answer,
# independently of whether its words survive corruption.
CASES = [
    ("supported-literal", 1, "Thư viện đóng cửa lúc sáu giờ.", "Đóng cửa lúc sáu giờ."),
    ("supported-literal", 1, "Phòng họp mở cửa lúc chín giờ.", "Mở cửa lúc chín giờ."),
    ("supported-literal", 1, "Quán nghỉ vào thứ tư.", "Nghỉ vào thứ tư."),
    ("supported-literal", 1, "Máy đo lưu kết quả mỗi phút.", "Lưu kết quả mỗi phút."),
    ("supported-paraphrase", 1, "Phí gửi xe là không đồng.", "Gửi xe miễn phí."),
    ("supported-paraphrase", 1, "Cửa hàng bắt đầu bán lúc 8 giờ.", "Mở cửa lúc tám giờ."),
    ("supported-paraphrase", 1, "Đơn hàng tới vào ngày kế tiếp.", "Đơn hàng đến vào ngày tiếp theo."),
    ("supported-paraphrase", 1, "Lịch họp được chuyển sang thứ sáu.", "Cuộc họp dời tới thứ sáu."),
    ("contradiction", 0, "Thư viện không mở cửa Chủ nhật.", "Thư viện mở cửa Chủ nhật."),
    ("contradiction", 0, "Cửa chính mở lúc chín giờ. Cửa phụ mở lúc tám giờ.", "Cửa chính mở lúc tám giờ."),
    ("contradiction", 0, "Bút xanh giá năm nghìn. Bút đỏ giá ba nghìn.", "Bút đỏ giá năm nghìn."),
    ("contradiction", 0, "Minh không được phép vào phòng máy.", "Minh được phép vào phòng máy."),
    ("unsupported", 0, "Cửa hàng nằm cạnh bưu điện.", "Cửa hàng đóng cửa lúc tám giờ."),
    ("unsupported", 0, "Hồ sơ được nhận từ thứ hai.", "Mỗi hồ sơ có hai người duyệt."),
    ("unsupported", 0, "Tủ đồ nằm cạnh bàn trực.", "Tủ đồ đặt phía tây."),
    ("unsupported", 0, "Khách được phép cầm sách.", "Khách được phép cấm sách."),
    ("abstention", None, "Bảng chưa ghi dữ liệu.", "..."),
]

# Deliberate character-edit proxy, not outputs from an OCR engine.
OCR_EDITS = (("ộ", "ô"), ("ọ", "o"), ("ở", "ơ"), ("á", "a"), ("ứ", "u"), ("ư", "u"))


def strip_diacritics(text):
    return "".join(
        char for char in unicodedata.normalize("NFD", text.translate(str.maketrans("đĐ", "dD")))
        if unicodedata.category(char) != "Mn"
    )

def ocr_proxy(text):
    for old, new in OCR_EDITS:
        text = text.replace(old, new)
    return text

def records(context_transform, answer_transform):
    return [
        {"question": "Thông tin nào được đoạn trích xác nhận?",
         "context": context_transform(context), "answer": answer_transform(answer)}
        for _, _, context, answer in CASES
    ]

def metrics(scores):
    counts = {key: 0 for key in ["tp", "tn", "fp", "fn", "abstained_scored", "expected_abstention"]}
    for (_, gold, _, _), score in zip(CASES, scores, strict=True):
        if gold is None:
            if score is not None:
                raise ValueError("Punctuation fixture did not abstain")
            counts["expected_abstention"] += 1
        elif score is None:
            counts["abstained_scored"] += 1
        else:
            counts[{(1, 1): "tp", (0, 0): "tn", (0, 1): "fp", (1, 0): "fn"}[gold, score]] += 1
    n = sum(gold is not None for _, gold, _, _ in CASES)
    return {
        **counts,
        "accuracy_including_abstentions_as_incorrect": (counts["tp"] + counts["tn"]) / n,
        "coverage": (n - counts["abstained_scored"]) / n,
        "supported_recall": counts["tp"] / sum(gold == 1 for _, gold, _, _ in CASES),
        "false_positive_rate": counts["fp"] / sum(gold == 0 for _, gold, _, _ in CASES),
    }

def execute(binary, dataset, directory, expected_method="lexical_subset_heuristic_v1"):
    data = (json.dumps(dataset, ensure_ascii=False, sort_keys=True) + "\n").encode()
    dataset_path = Path(directory) / "eval.json"
    dataset_path.write_bytes(data)
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("LLMOPS_", "RAGOPS_")) and k != "OPENAI_API_KEY"}
    output = subprocess.run(
        [binary, "eval", "--dataset", dataset_path],
        cwd=directory, env=env, check=True, timeout=15, capture_output=True,
    )
    report = json.loads(output.stdout)
    digest = hashlib.sha256(data).hexdigest()
    if (report["method"] != expected_method or report["schema_version"] != 1
            or report["dataset_sha256"] != digest
            or any(report[key] is not None for key in ("estimated_usd", "model", "price_provenance"))
            or [r["index"] for r in report["rows"]] != list(range(1, len(CASES) + 1))):
        raise ValueError("Unexpected offline CLI report")
    scores = [r["score"] for r in report["rows"]]
    if any(row["error"] != ("no_lexical_tokens" if score is None else None)
           for row, score in zip(report["rows"], scores, strict=True)):
        raise ValueError("Unexpected abstention or row error marker")
    valid = [s for s in scores if s is not None and type(s) is int and s in (0, 1)]
    if (len(valid) != report["evaluated"] or len(CASES)-len(valid) != report["failed_or_abstained"]
            or not valid or not math.isclose(report["mean_score"], sum(valid)/len(valid))):
        raise ValueError("Inconsistent offline scores")
    return {"dataset_sha256": digest, "cli_mean_score": report["mean_score"],
            "scores": scores, "metrics": metrics(scores)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--method", choices=("lexical_subset_heuristic_v1",
                                             "lexical_subset_heuristic_nfc_v2"),
                        default="lexical_subset_heuristic_v1",
                        help="Require this exact evaluator identity; default preserves v1 replay")
    args = parser.parse_args()

    def identity(text):
        return text

    conditions = {
        "clean": (identity, identity),
        "context_without_diacritics": (strip_diacritics, identity),
        "context_ocr_character_proxy": (ocr_proxy, identity),
        "both_fields_diacritic_folded": (strip_diacritics, strip_diacritics),
        "context_nfd_answer_nfc": (lambda text: unicodedata.normalize("NFD", text), identity),
        "context_nfd_then_nfc": (
            lambda text: unicodedata.normalize("NFC", unicodedata.normalize("NFD", text)),
            identity,
        ),
    }
    binary = args.binary.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="llmops-vietnamese-eval-") as directory:
        results = {name: execute(binary, records(*transforms), directory, args.method)
                   for name, transforms in conditions.items()}
        if execute(binary, records(identity, identity), directory, args.method) != results["clean"]:
            raise ValueError("Offline clean run not reproducible")
        if results["context_nfd_then_nfc"] != results["clean"]:
            raise ValueError("Round-trip Unicode normalization did not reproduce the clean run")
    output = {
        "method": args.method,
        "fixture_provenance": "synthetic project-authored (MIT); labels refer to original contexts",
        "labels": [{"id": index, "category": kind, "supported": label}
                   for index, (kind, label, _, _) in enumerate(CASES, 1)],
        "results": results,
    }
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")

if __name__ == "__main__":
    main()
