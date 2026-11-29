"""Generate crisp architecture, pipeline, model, CI/CD, and spatial EDA diagrams for the URD report."""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

OUT_DIR = Path(__file__).resolve().parent.parent / "reports" / "design"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
plt.rcParams["axes.unicode_minus"] = False


def draw_box(ax, x, y, w, h, title, sub="", fc="#e0f2fe", ec="#0284c7", title_color="#0f172a"):
    box = patches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
        facecolor=fc, edgecolor=ec, linewidth=1.8
    )
    ax.add_patch(box)
    if sub:
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center",
                fontsize=7.8, color="#334155")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color=title_color)


def arrow(ax, x1, y1, x2, y2, color="#475569"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.4", color=color, lw=1.6))


def gen_system_overview():
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    ax.text(5, 4.3, "KIẾN TRÚC TỔNG THỂ HỆ THỐNG DỰ BÁO NHIỆT ĐỘ ĐA TRẠM (TIMEXER-DINOV3)",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#0f172a")

    # Layer 1: Data
    draw_box(ax, 0.3, 2.5, 2.0, 1.2, "1. Tầng Dữ liệu", "6 trạm Hà Nội (5 phút)\n6.31M bản ghi • 67 cột", "#f1f5f9", "#64748b")
    draw_box(ax, 2.7, 2.5, 2.0, 1.2, "2. Tiền xử lý & Ảnh", "Validate 0% NaN\nMã hóa 3 kênh 224×224", "#e0f2fe", "#0284c7")
    draw_box(ax, 5.1, 2.5, 2.1, 1.2, "3. Mô hình DINOv3", "ViT-S/16 Backbone\nRegression Head (6 trạm)", "#dbeafe", "#1d4ed8")
    draw_box(ax, 7.6, 2.5, 2.1, 1.2, "4. FastAPI Serving", "GET /health, /metadata\nPOST /predict (1.25 ms)", "#d1fae5", "#059669")

    arrow(ax, 2.32, 3.1, 2.68, 3.1)
    arrow(ax, 4.72, 3.1, 5.08, 3.1)
    arrow(ax, 7.22, 3.1, 7.58, 3.1)

    # Layer 2: Infra & UI
    draw_box(ax, 0.3, 0.5, 2.8, 1.2, "Manifest & Kiểm định", "SHA-256 raw.json / split.json\nKaggle Benchmark CC-BY-4.0", "#fef3c7", "#d97706")
    draw_box(ax, 3.6, 0.5, 2.8, 1.2, "CI/CD & Docker Non-Root", "54 Pytest + Flake8\nDocker Hub (appuser 10001)", "#ede9fe", "#7c3aed")
    draw_box(ax, 6.9, 0.5, 2.8, 1.2, "Web UI (GitHub Pages)", "Dashboard 6 trạm Hà Nội\nBiểu đồ chuỗi thời gian 60p", "#fce7f3", "#db2777")

    arrow(ax, 1.3, 2.48, 1.7, 1.72)
    arrow(ax, 6.15, 2.48, 5.0, 1.72)
    arrow(ax, 8.65, 2.48, 8.3, 1.72)

    plt.tight_layout()
    fig.savefig(OUT_DIR / "arch_system_overview.png")
    plt.close(fig)


def gen_data_pipeline():
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.axis("off")

    ax.text(5, 3.9, "QUY TRÌNH XỬ LÝ CHUỖI THỜI GIAN & CHỐNG RÒ RỈ DỮ LIỆU TƯƠNG LAI",
            ha="center", va="center", fontsize=11, fontweight="bold", color="#0f172a")

    # Timeline bar
    ax.add_patch(patches.Rectangle((0.5, 2.7), 6.3, 0.65, facecolor="#bfdbfe", edgecolor="#1d4ed8", lw=1.5))
    ax.text(3.65, 3.02, "TẬP HUẤN LUYỆN (TRAIN 70%) — Fit StandardFeatureScaler", ha="center", va="center", fontsize=9, fontweight="bold")
    ax.add_patch(patches.Rectangle((6.8, 2.7), 1.35, 0.65, facecolor="#fde68a", edgecolor="#d97706", lw=1.5))
    ax.text(7.47, 3.02, "VAL (15%)", ha="center", va="center", fontsize=8.5, fontweight="bold")
    ax.add_patch(patches.Rectangle((8.15, 2.7), 1.35, 0.65, facecolor="#bbf7d0", edgecolor="#059669", lw=1.5))
    ax.text(8.82, 3.02, "TEST (15%)", ha="center", va="center", fontsize=8.5, fontweight="bold")

    # Sliding Window
    draw_box(ax, 0.5, 0.7, 2.7, 1.2, "Cửa sổ Lookback", "T = 72 bước (6 giờ)\nD = 66 biến (6 trạm × 11)", "#f8fafc", "#475569")
    draw_box(ax, 3.7, 0.7, 2.6, 1.2, "Mã hóa ảnh 3 kênh", "Kênh R: Giá trị chuẩn hóa\nKênh G: Sai phân bậc 1 | B: Mean", "#e0f2fe", "#0284c7")
    draw_box(ax, 6.8, 0.7, 2.7, 1.2, "Đầu ra Horizon", "t + 12 bước (t + 60 phút)\n6 giá trị nhiệt độ (°C)", "#d1fae5", "#059669")

    arrow(ax, 3.22, 1.3, 3.68, 1.3)
    arrow(ax, 6.32, 1.3, 6.78, 1.3)
    arrow(ax, 3.65, 2.68, 1.85, 1.92)

    plt.tight_layout()
    fig.savefig(OUT_DIR / "arch_data_pipeline.png")
    plt.close(fig)


def gen_dinov3_model():
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.axis("off")

    ax.text(5, 3.9, "KIẾN TRÚC MÔ HÌNH DINOv3FORECASTER (22.1M THAM SỐ • 58.3K TRAINABLE)",
            ha="center", va="center", fontsize=11, fontweight="bold", color="#0f172a")

    draw_box(ax, 0.3, 1.5, 1.7, 1.5, "Input Window", "(B, 72, 66)\nFloat32 Tensor", "#f1f5f9", "#64748b")
    draw_box(ax, 2.3, 1.5, 1.9, 1.5, "Bilinear Resize", "(B, 3, 224, 224)\nImageNet Norm", "#e0f2fe", "#0284c7")
    draw_box(ax, 4.5, 1.5, 2.2, 1.5, "DINOv3 ViT-S/16\n(Frozen Backbone)", "Patch 16×16 • Dim 384\n[CLS] Token (B, 384)", "#dbeafe", "#1d4ed8")
    draw_box(ax, 7.0, 1.5, 1.5, 1.5, "Regression\nHead (MLP)", "LayerNorm + Linear\n384 → 128 → 6", "#fef3c7", "#d97706")
    draw_box(ax, 8.8, 1.5, 1.0, 1.5, "Output", "(B, 6)\n6 trạm °C", "#d1fae5", "#059669")

    arrow(ax, 2.02, 2.25, 2.28, 2.25)
    arrow(ax, 4.22, 2.25, 4.48, 2.25)
    arrow(ax, 6.72, 2.25, 6.98, 2.25)
    arrow(ax, 8.52, 2.25, 8.78, 2.25)

    ax.text(5.6, 0.7, "Tổng tham số: 22,114,886 | Đóng băng backbone giúp huấn luyện nhanh trên CPU & chống overfitting",
            ha="center", va="center", fontsize=9, style="italic", color="#334155")

    plt.tight_layout()
    fig.savefig(OUT_DIR / "arch_dinov3_model.png")
    plt.close(fig)


def gen_cicd_deploy():
    fig, ax = plt.subplots(figsize=(10, 4.0), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.0)
    ax.axis("off")

    ax.text(5, 3.7, "QUY TRÌNH TỰ ĐỘNG HÓA CI/CD & TRIỂN KHAI CONTAINER",
            ha="center", va="center", fontsize=11, fontweight="bold", color="#0f172a")

    draw_box(ax, 0.3, 1.5, 1.8, 1.4, "Git Push / PR", "Nhánh main\nGitHub Repo", "#f1f5f9", "#475569")
    draw_box(ax, 2.5, 1.5, 2.2, 1.4, "CI Pipeline (ci.yml)", "Flake8 Lint Check\n54/54 Pytest Pass", "#d1fae5", "#059669")
    draw_box(ax, 5.1, 1.5, 2.2, 1.4, "CD Pipeline (release)", "Docker Build Bookworm\nNon-root appuser", "#e0f2fe", "#0284c7")
    draw_box(ax, 7.7, 2.1, 2.0, 1.0, "Docker Hub", "nguyenthuanhoa/\nhanoi-temperature", "#dbeafe", "#1d4ed8")
    draw_box(ax, 7.7, 0.7, 2.0, 1.0, "GitHub Pages", "Web UI Trực tuyến\nHTTPS 24/7", "#fce7f3", "#db2777")

    arrow(ax, 2.12, 2.2, 2.48, 2.2)
    arrow(ax, 4.72, 2.2, 5.08, 2.2)
    arrow(ax, 7.32, 2.4, 7.68, 2.6)
    arrow(ax, 7.32, 1.9, 7.68, 1.2)

    plt.tight_layout()
    fig.savefig(OUT_DIR / "arch_cicd_deploy.png")
    plt.close(fig)


def gen_eda_stations():
    stations = ["st01\nHoàn Kiếm", "st02\nBa Đình", "st03\nCầu Giấy", "st04\nHà Đông", "st05\nĐông Anh", "st06\nSóc Sơn"]
    ridge_mae = [0.1814, 0.2248, 0.2361, 0.2445, 0.1712, 0.2529]
    lgbm_mae = [0.1989, 0.2476, 0.2563, 0.2413, 0.2103, 0.2595]
    dinov3_mae = [1.5017, 1.4833, 1.4983, 1.5193, 1.5108, 1.4928]

    x = np.arange(len(stations))
    w = 0.26

    fig, ax = plt.subplots(figsize=(10, 4.4), dpi=200)
    ax.bar(x - w, ridge_mae, width=w, label="Ridge (Macro MAE: 0.2185°C)", color="#0284c7")
    ax.bar(x, lgbm_mae, width=w, label="LightGBM (Macro MAE: 0.2357°C)", color="#10b981")
    ax.bar(x + w, dinov3_mae, width=w, label="DINOv3Forecaster (Macro MAE: 1.5010°C)", color="#f59e0b")

    ax.set_xticks(x)
    ax.set_xticklabels(stations, fontsize=9, fontweight="bold")
    ax.set_ylabel("Sai số tuyệt đối trung bình MAE (°C)", fontsize=9.5, fontweight="bold")
    ax.set_title("ĐỐI CHIẾU SAI SỐ MAE TRÊN TỪNG TRẠM QUAN TRẮC HÀ NỘI (TẬP TEST)", fontsize=11, fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend(fontsize=8.5, loc="upper right")

    plt.tight_layout()
    fig.savefig(OUT_DIR / "eda_stations_mae.png")
    plt.close(fig)


if __name__ == "__main__":
    gen_system_overview()
    gen_data_pipeline()
    gen_dinov3_model()
    gen_cicd_deploy()
    gen_eda_stations()
    print("All 5 diagrams generated in", OUT_DIR)
