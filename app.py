"""Ứng dụng Streamlit tính toán độ chặt nền cát, đất đắp bằng phương pháp dao vòng."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Độ chặt nền cát, đất đắp bằng phương pháp dao vòng",
    page_icon="📐",
    layout="wide",
)

PROJECT_ROOT = Path(__file__).parent
LOGO_FILE = PROJECT_ROOT / "logo.png"

DEFAULTS = {
    "gamma_wet_value": 1.95,
    "moisture_pct_value": 8.0,
    "gamma_dry_max_value": 2.05,
    "k_required_value": 98.0,
}


def parse_vn_number(raw: str) -> float:
    """Cho phép nhập số sử dụng dấu phẩy hoặc chấm làm phần thập phân."""
    if raw is None:
        raise ValueError("Giá trị trống.")
    cleaned = raw.strip().replace(" ", "")
    if not cleaned:
        raise ValueError("Giá trị trống.")
    if "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        return float(cleaned)
    except ValueError as exc:
        raise ValueError(f"Không thể chuyển '{raw}' sang số.") from exc


def format_vn_number(value: float, decimals: int = 2) -> str:
    """Định dạng số với dấu phẩy thập phân theo thói quen Việt Nam."""
    formatted = f"{value:.{decimals}f}"
    return formatted.replace(".", ",")


for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

TEXT_DEFAULTS = {
    "gamma_wet_text": format_vn_number(DEFAULTS["gamma_wet_value"], 3),
    "moisture_pct_text": format_vn_number(DEFAULTS["moisture_pct_value"], 2),
    "gamma_dry_max_text": format_vn_number(DEFAULTS["gamma_dry_max_value"], 3),
    "k_required_text": format_vn_number(DEFAULTS["k_required_value"], 1),
    "gamma_mass_wet_text": "",
    "gamma_mass_container_text": "",
    "gamma_volume_text": "",
    "moisture_mass_wet_text": "",
    "moisture_mass_dry_text": "",
}

for key, value in TEXT_DEFAULTS.items():
    st.session_state.setdefault(key, value)


@dataclass
class CompactionResult:
    gamma_dry: float
    degree: float
    meets_spec: bool
    delta: float


def calc_compaction(gamma_wet: float, moisture_pct: float, gamma_dry_max: float, k_required: float) -> CompactionResult:
    """Tính γ_d và độ chặt K."""
    if gamma_wet <= 0 or gamma_dry_max <= 0:
        raise ValueError("Khối lượng thể tích phải lớn hơn 0.")

    gamma_dry = gamma_wet / (1.0 + moisture_pct / 100.0)
    degree = gamma_dry / gamma_dry_max * 100.0
    delta = degree - k_required
    return CompactionResult(
        gamma_dry=gamma_dry,
        degree=degree,
        meets_spec=degree >= k_required,
        delta=delta,
    )


def calc_gamma_wet(mass_wet: float, mass_container: float, volume_cm3: float) -> float:
    """Tính γ_wet từ khối lượng và thể tích."""
    if volume_cm3 <= 0:
        raise ValueError("Thể tích phải lớn hơn 0.")
    net_mass = mass_wet - mass_container
    if net_mass <= 0:
        raise ValueError("Khối lượng mẫu phải lớn hơn khối lượng dụng cụ.")
    return net_mass / volume_cm3


def calc_moisture_natural(mass_wet: float, mass_dry: float) -> float:
    """Tính độ ẩm tự nhiên w (%) từ kết quả sấy."""
    if mass_dry <= 0:
        raise ValueError("Khối lượng mẫu khô phải lớn hơn 0.")
    if mass_wet <= mass_dry:
        raise ValueError("Khối lượng mẫu ẩm phải lớn hơn khối lượng mẫu khô.")
    return (mass_wet - mass_dry) / mass_dry * 100.0


def render_sidebar():
    with st.sidebar:
        if LOGO_FILE.exists():
            st.image(str(LOGO_FILE), use_container_width=True)
            st.markdown(
                "<div style='text-align:center;color:#0a5ad4;font-weight:600'>"
                "CÔNG TY TỨ HỮU"
                "</div>",
                unsafe_allow_html=True,
            )
        else:
            st.info("Thêm tệp `logo.png` vào thư mục dự án để hiển thị logo.")
        st.markdown(
            "<div style='text-align:center;color:#0a5ad4;font-weight:600'>MR TUẤN – 0946.135.156</div>",
            unsafe_allow_html=True,
        )
        st.markdown("---")
        st.header("Hướng dẫn nhanh")
        st.markdown(
            """
            1. Nhập **γ ướt hiện trường** (g/cm³) và **độ ẩm tự nhiên** (%).
            2. Cung cấp **γmax** từ kết quả Proctor.
            3. Tùy chọn đặt **K yêu cầu** (thường 95–98%).
            4. Bấm **Tính toán** để nhận kết quả và đánh giá.
            """
        )
        st.markdown("---")
        st.caption(
            "Ứng dụng tham khảo tiêu chuẩn TCVN 12791:2020, 22TCN02-71."
        )


def render_gamma_helper() -> None:
    with st.expander("🧮 Hỗ trợ tính γ ướt hiện trường (dao vòng)"):
        st.caption("Nhập dữ liệu đo để tự động tính khối lượng thể tích ướt γ (g/cm³).")
        col1, col2, col3 = st.columns(3)
        col1.text_input(
            "Khối lượng mẫu ẩm + dụng cụ (g)",
            key="gamma_mass_wet_text",
        )
        col2.text_input(
            "Khối lượng dụng cụ rỗng (g)",
            key="gamma_mass_container_text",
        )
        col3.text_input(
            "Thể tích dao vòng (cm³)",
            key="gamma_volume_text",
        )

        helper_placeholder = st.empty()
        if st.button("Tính γ ướt", type="secondary"):
            try:
                mass_wet = parse_vn_number(st.session_state["gamma_mass_wet_text"])
                mass_container = parse_vn_number(st.session_state["gamma_mass_container_text"])
                volume = parse_vn_number(st.session_state["gamma_volume_text"])
                gamma = calc_gamma_wet(mass_wet, mass_container, volume)
            except ValueError as exc:
                helper_placeholder.error(str(exc))
            else:
                st.session_state["gamma_wet_value"] = gamma
                st.session_state["gamma_wet_text"] = format_vn_number(gamma, 3)
                helper_placeholder.success(
                    f"γ ướt = {format_vn_number(gamma, 3)} g/cm³. Ô nhập chính đã được cập nhật tự động."
                )


def render_moisture_helper() -> None:
    with st.expander("💧 Hỗ trợ tính độ ẩm tự nhiên w (%)"):
        st.caption("Nhập khối lượng mẫu ẩm và khô sau sấy để tính độ ẩm natural moisture.")
        col1, col2 = st.columns(2)
        col1.text_input("Khối lượng mẫu ẩm (g)", key="moisture_mass_wet_text")
        col2.text_input("Khối lượng mẫu khô sau sấy (g)", key="moisture_mass_dry_text")

        helper_placeholder = st.empty()
        if st.button("Tính độ ẩm w", type="secondary", key="calc_moisture_btn"):
            try:
                mass_wet = parse_vn_number(st.session_state["moisture_mass_wet_text"])
                mass_dry = parse_vn_number(st.session_state["moisture_mass_dry_text"])
                moisture = calc_moisture_natural(mass_wet, mass_dry)
            except ValueError as exc:
                helper_placeholder.error(str(exc))
            else:
                st.session_state["moisture_pct_value"] = moisture
                st.session_state["moisture_pct_text"] = format_vn_number(moisture, 2)
                helper_placeholder.success(
                    f"w = {format_vn_number(moisture, 2)} %. Ô nhập chính đã được cập nhật tự động."
                )


def render_results(result: CompactionResult, k_required: float, inputs: dict[str, float]) -> None:
    cols = st.columns(3)
    cols[0].metric("γ khô thực đo (g/cm³)", format_vn_number(result.gamma_dry, 3))
    cols[1].metric("K thực tế (%)", format_vn_number(result.degree, 1))
    cols[2].metric("Yêu cầu K (%)", format_vn_number(k_required, 1))

    st.markdown("---")

    detail_df = pd.DataFrame(
        {
            "Thông số": ["γ ướt", "γ khô", "γ khô max", "Độ ẩm w", "Độ chặt K", "Chênh lệch (K thực - K yc)"],
            "Giá trị": [
                f"{format_vn_number(inputs['gamma_wet'], 3)} g/cm³",
                f"{format_vn_number(result.gamma_dry, 3)} g/cm³",
                f"{format_vn_number(inputs['gamma_dry_max'], 3)} g/cm³",
                f"{format_vn_number(inputs['moisture_pct'], 2)} %",
                f"{format_vn_number(result.degree, 1)} %",
                f"{format_vn_number(result.delta, 1)} %",
            ],
        }
    )
    st.dataframe(detail_df, hide_index=True, use_container_width=True)

    st.caption("Đánh giá đạt/không đạt dựa trên đối chiếu hồ sơ nghiệm thu hiện trường.")


def render_recommendations(result: CompactionResult) -> None:
    st.subheader("Khuyến nghị kiểm soát chất lượng")
    bullets = [
        "So sánh K với mức nghiệm thu tiêu chuẩn (95–100% tùy hạng mục).",
        "Theo dõi sai khác độ ẩm so với w_opt để điều chỉnh lượng nước trước khi đầm.",
        "Lặp lại đo độ chặt với tối thiểu 3 điểm độc lập cho mỗi lớp đắp.",
        "Ghi chép kết quả theo mẫu biểu được duyệt.",
    ]
    if result.delta < 0:
        bullets.insert(
            0,
            "Đề xuất tăng số lượt đầm hoặc giảm chiều dày lớp rải để nâng cao K.",
        )
    st.markdown("\n".join(f"- {item}" for item in bullets))


render_sidebar()
st.title("Tính toán độ chặt K nền cát, đất đắp bằng phương pháp dao vòng")
st.write(
    "Nhập số liệu hiện trường và kết quả thí nghiệm Proctor để xác định độ chặt K theo tiêu chuẩn."
)

render_gamma_helper()
render_moisture_helper()

with st.form("compaction_form"):
    col_a, col_b = st.columns(2)
    col_a.text_input("γ ướt hiện trường (g/cm³)", key="gamma_wet_text")
    col_a.text_input("Độ ẩm tự nhiên w (%)", key="moisture_pct_text")

    col_b.text_input("γ khô lớn nhất từ Proctor (g/cm³)", key="gamma_dry_max_text")
    col_b.text_input("K yêu cầu (%)", key="k_required_text")

    submitted = st.form_submit_button("Tính toán", type="primary")


if submitted:
    parse_errors: list[str] = []
    try:
        gamma_wet = parse_vn_number(st.session_state["gamma_wet_text"])
        st.session_state["gamma_wet_value"] = gamma_wet
    except ValueError:
        parse_errors.append("Giá trị γ ướt hiện trường không hợp lệ.")

    try:
        moisture_pct = parse_vn_number(st.session_state["moisture_pct_text"])
        st.session_state["moisture_pct_value"] = moisture_pct
    except ValueError:
        parse_errors.append("Giá trị độ ẩm tự nhiên không hợp lệ.")

    try:
        gamma_dry_max = parse_vn_number(st.session_state["gamma_dry_max_text"])
        st.session_state["gamma_dry_max_value"] = gamma_dry_max
    except ValueError:
        parse_errors.append("Giá trị γ khô lớn nhất không hợp lệ.")

    try:
        k_required = parse_vn_number(st.session_state["k_required_text"])
        st.session_state["k_required_value"] = k_required
    except ValueError:
        parse_errors.append("Giá trị K yêu cầu không hợp lệ.")

    if parse_errors:
        st.error("\n".join(parse_errors))
    else:
        input_state = {
            "gamma_wet": gamma_wet,
            "moisture_pct": moisture_pct,
            "gamma_dry_max": gamma_dry_max,
            "k_required": k_required,
        }
        try:
            result = calc_compaction(gamma_wet, moisture_pct, gamma_dry_max, k_required)
        except ValueError as exc:
            st.error(str(exc))
        else:
            render_results(result, k_required, input_state)
            render_recommendations(result)
else:
    st.info("Điền số liệu và bấm **Tính toán** để xem kết quả.")

